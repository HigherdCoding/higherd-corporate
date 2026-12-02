#!/usr/bin/env python3
"""Audit the delivered Revision 4 visitor journeys without executing browser code.

Run only after build_website.py has completed. The audit reads the generated HTML,
local script sources, sitemap and journey proposal, then writes a standalone JSON
report. Main-content links count toward a journey; header/footer shortcuts do not.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urlsplit

from lxml import html


HERE = Path(__file__).resolve().parent
STREAMS = {"project-management", "project-intelligence", "workforce-management", "workforce-intelligence"}
CASE_IDS = {"18", "19", "20", "21"}
REQUIRED_MEDIA_ROLES = ("environment", "challenge", "evidence", "gallery-1", "gallery-2", "gallery-3")
FORBIDDEN_GALLERY_HOSTS = ("figma.com", "sharepoint.com")
ALLOWED_SCENARIOS = {"commercial_800"}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def compact_text(node, limit=180):
    return re.sub(r"\s+", " ", " ".join(node.itertext())).strip()[:limit]


def has_class(node, name):
    return name in (node.get("class") or "").split()


def forbidden_gallery_host(href):
    hostname = (urlsplit(href).hostname or "").lower()
    return any(hostname == suffix or hostname.endswith("." + suffix) for suffix in FORBIDDEN_GALLERY_HOSTS)


class Auditor:
    def __init__(self, args):
        self.args = args
        self.html_root = args.html_root.resolve()
        self.sitemap = load_json(args.sitemap)
        self.proposal = load_json(args.proposal)
        self.pages = self.sitemap["pages"]
        self.by_id = {p["id"]: p for p in self.pages}
        self.languages = self.sitemap.get("languages", ["DE", "EN"])
        self.expected_files = {
            (self.html_root / language / (page["slug"] + ".html")).resolve(): (language, page["id"])
            for language in self.languages for page in self.pages
        }
        self.reference_host = (urlsplit(self.sitemap.get("reference_origin", "")).hostname or "").lower()
        self.docs = {}
        self.ids = {}
        self.links = []
        self.page_reports = []
        self.issues = []
        self.warnings = []
        self.edges = defaultdict(list)
        self.contact_prefill = []
        self.script_sources_checked = set()

    def issue(self, code, **detail):
        self.issues.append({"code": code, **detail})

    def document(self, path):
        path = path.resolve()
        if path not in self.docs:
            self.docs[path] = html.fromstring(path.read_bytes())
            self.ids[path] = Counter(self.docs[path].xpath("//@id"))
            self.ids[path].update(self.docs[path].xpath("//a[@name]/@name"))
        return self.docs[path]

    def resolve_link(self, href, source_path, language, page_id):
        """Resolve an actual delivered href; never excuse a missing file using the sitemap."""
        result = {"href": href, "internal": False, "valid": True}
        if not href or href.strip() == "#":
            self.issue("placeholder_main_href", language=language, page=page_id, href=href)
            return {**result, "valid": False}
        try:
            parsed = urlsplit(href)
        except ValueError as exc:
            self.issue("invalid_main_href", language=language, page=page_id, href=href, detail=str(exc))
            return {**result, "valid": False}
        scheme = parsed.scheme.lower()
        hostname = (parsed.hostname or "").lower()
        if hostname or scheme in {"http", "https"}:
            if self.reference_host and hostname == self.reference_host:
                self.issue("internal_link_leaves_delivered_site", language=language, page=page_id, href=href)
                result["valid"] = False
            result["external_host"] = hostname
            return result
        if scheme in {"mailto", "tel"}:
            result["action_scheme"] = scheme
            return result
        if scheme:
            self.issue("unsupported_main_link_scheme", language=language, page=page_id, href=href, scheme=scheme)
            return {**result, "valid": False}
        result["internal"] = True
        path_text = unquote(parsed.path)
        if not path_text:
            target = source_path
        elif path_text.startswith("/"):
            target = self.html_root / path_text.lstrip("/")
        else:
            target = source_path.parent / path_text
        target = target.resolve()
        result.update(target_file=str(target), fragment=unquote(parsed.fragment), query=parse_qs(parsed.query, keep_blank_values=True))
        try:
            target.relative_to(self.html_root)
        except ValueError:
            self.issue("internal_link_escapes_delivery", language=language, page=page_id, href=href, target_file=str(target))
            return {**result, "valid": False}
        if not target.is_file():
            self.issue("missing_internal_link_target", language=language, page=page_id, href=href, target_file=str(target))
            return {**result, "valid": False}
        if target.suffix.lower() in {".html", ".htm"}:
            canonical = self.expected_files.get(target)
            if not canonical:
                self.issue("noncanonical_internal_html_target", language=language, page=page_id, href=href, target_file=str(target))
                result["valid"] = False
            else:
                result.update(target_language=canonical[0], target_page=canonical[1])
            self.document(target)
            fragment = result["fragment"]
            if fragment and self.ids[target][fragment] == 0:
                self.issue("missing_internal_fragment", language=language, page=page_id, href=href, fragment=fragment)
                result["valid"] = False
            elif fragment and self.ids[target][fragment] > 1:
                self.issue("ambiguous_internal_fragment", language=language, page=page_id, href=href, fragment=fragment, matches=self.ids[target][fragment])
                result["valid"] = False
        elif result["fragment"]:
            self.warnings.append({"code": "non_html_fragment_not_checked", "language": language, "page": page_id, "href": href})
        return result

    def validate_contact_query(self, link, language, page_id):
        if link.get("target_page") != "25":
            return
        query = link.get("query", {})
        for key in ("interest", "case", "from", "scenario"):
            values = query.get(key, [])
            if len(values) > 1:
                self.issue("ambiguous_contact_query", language=language, page=page_id, href=link["href"], parameter=key, values=values)
        allowed = {"interest": STREAMS, "case": CASE_IDS, "from": set(self.by_id), "scenario": ALLOWED_SCENARIOS}
        for key, choices in allowed.items():
            for value in query.get(key, []):
                if value not in choices:
                    self.issue("invalid_contact_context", language=language, page=page_id, href=link["href"], parameter=key, value=value)

    def script_text(self, doc, source_path):
        chunks = []
        for script in doc.xpath("//script"):
            src = script.get("src")
            if not src:
                chunks.append(script.text or "")
                continue
            parsed = urlsplit(src)
            if parsed.scheme or parsed.netloc:
                continue
            source = (self.html_root / parsed.path.lstrip("/")) if parsed.path.startswith("/") else source_path.parent / parsed.path
            source = source.resolve()
            if source.is_file():
                chunks.append(source.read_text(encoding="utf-8"))
                self.script_sources_checked.add(str(source))
        return "\n".join(chunks)

    def audit_contact_prefill(self, doc, source_path, language):
        selects = doc.xpath('//*[@id="requestType"]')
        subject_fields = doc.xpath('//*[@id="subject"]')
        option_values = set(selects[0].xpath(".//option/@value")) if selects else set()
        script = self.script_text(doc, source_path)
        checks = {
            "requestType_field_present": len(selects) == 1,
            "subject_field_present": len(subject_fields) == 1,
            "four_stream_values_available": STREAMS.issubset(option_values),
            "uses_URLSearchParams": "URLSearchParams" in script,
            "references_requestType": "requestType" in script,
            "references_subject": "subject" in script,
            "references_interest_query": bool(re.search(r"[\"']interest[\"']", script)),
            "references_case_query": bool(re.search(r"[\"']case[\"']", script)),
            "references_from_query": bool(re.search(r"[\"']from[\"']", script)),
            "sets_field_values": ".value" in script,
        }
        for check, passed in checks.items():
            if not passed:
                self.issue("missing_contact_prefill_requirement", language=language, page="25", requirement=check)
        self.contact_prefill.append({"language": language, "checks": checks, "option_values": sorted(option_values),
                                     "scope": "Static source inspection only; runtime prefill and preservation of edited fields require browser verification."})

    def audit_image_context(self, main, page_id, language):
        records = []
        for role in REQUIRED_MEDIA_ROLES:
            images = main.xpath('.//img[@data-media-role=$role]', role=role)
            if len(images) != 1:
                self.issue("missing_or_duplicate_story_image", language=language, page=page_id, role=role, count=len(images))
            for image in images:
                chain = [image, *image.iterancestors()]
                context = next((node for node in chain if node.get("data-loop-case") and node.get("data-loop-role")), None)
                if context is None:
                    self.issue("story_image_missing_context", language=language, page=page_id, role=role, asset=image.get("data-source-asset"))
                record = {"role": role, "asset": image.get("data-source-asset"),
                          "case_context": context.get("data-loop-case") if context is not None else None,
                          "role_context": context.get("data-loop-role") if context is not None else None,
                          "context_tag": context.tag if context is not None else None}
                if role.startswith("gallery-"):
                    card = next((node for node in chain if "data-r4-gallery" in node.attrib), None)
                    record["gallery_marker_present"] = card is not None
                    if card is None:
                        self.issue("gallery_image_missing_r4_marker", language=language, page=page_id, role=role)
                    else:
                        anchors = ([card] if card.tag == "a" and card.get("href") is not None else []) + card.xpath('.//a[@href]')
                        record["gallery_hrefs"] = [a.get("href") for a in anchors]
                        if not anchors:
                            self.issue("gallery_card_has_no_action", language=language, page=page_id, role=role)
                        if not compact_text(card):
                            self.issue("gallery_card_has_no_visible_caption", language=language, page=page_id, role=role)
                records.append(record)
        scopes = sorted({row["case_context"] for row in records if row["case_context"]})
        if len(scopes) > 1:
            self.warnings.append({"code": "multiple_story_scopes_need_editorial_review", "language": language, "page": page_id, "scopes": scopes,
                                  "detail": "Confirm that separate projects are explicitly related applications rather than implied successive states of one case."})
        return records

    def audit_page(self, page, language):
        pid = page["id"]
        source_path = self.html_root / language / (page["slug"] + ".html")
        if not source_path.is_file():
            self.issue("missing_html_page", language=language, page=pid, file=str(source_path))
            return
        doc = self.document(source_path)
        mains = doc.xpath("//main")
        if len(mains) != 1:
            self.issue("missing_or_duplicate_main", language=language, page=pid, count=len(mains))
            return
        main = mains[0]
        local_links = []
        for anchor in main.xpath('.//a[@href]'):
            link = self.resolve_link(anchor.get("href", ""), source_path, language, pid)
            link.update(language=language, page=pid, text=compact_text(anchor), in_loop_nav=any(has_class(n, "r4-loop-nav") for n in [anchor, *anchor.iterancestors()]))
            self.validate_contact_query(link, language, pid)
            self.links.append(link)
            local_links.append(link)
            if link.get("valid") and link.get("target_language") == language and link.get("target_page"):
                self.edges[(language, pid, link["target_page"])].append(link)
        gallery_roots = main.xpath('.//*[@data-r4-gallery or @data-r2-gallery]')
        forbidden_links = []
        for gallery in gallery_roots:
            anchors = ([gallery] if gallery.tag == "a" and gallery.get("href") else []) + gallery.xpath('.//a[@href]')
            for anchor in anchors:
                if forbidden_gallery_host(anchor.get("href", "")):
                    forbidden_links.append(anchor.get("href"))
        for href in sorted(set(forbidden_links)):
            self.issue("private_source_used_as_gallery_destination", language=language, page=pid, href=href)
        proposal = self.proposal["pages"].get(pid, {})
        row = {"language": language, "page": pid, "slug": page["slug"], "main_links": len(local_links),
               "internal_links": sum(link.get("internal", False) for link in local_links), "gallery_source_links": sorted(set(forbidden_links))}
        if "section7_heading" in proposal:
            navs = [node for node in main.iter() if has_class(node, "r4-loop-nav")]
            row["loop_nav_count"] = len(navs)
            if not navs:
                self.issue("missing_loop_navigation", language=language, page=pid)
            nav_targets = {link.get("target_page") for link in local_links if link["in_loop_nav"] and link.get("valid")}
            expected_targets = {proposal["canonical_case_page"], proposal["impact_page"], proposal["stream_page"], "25"} - {pid}
            for target in sorted(expected_targets - nav_targets):
                self.issue("loop_navigation_missing_destination", language=language, page=pid, target_page=target)
            row["loop_nav_targets"] = sorted(target for target in nav_targets if target)
            row["images"] = self.audit_image_context(main, pid, language)
            expected_query = proposal["final_secondary"]["query"]
            matching_context = [link["href"] for link in local_links if link.get("target_page") == "25" and link.get("valid")
                                and all(link.get("query", {}).get(key) == [value] for key, value in expected_query.items())]
            row["contextual_discovery_links"] = matching_context
            if not matching_context:
                self.issue("missing_contextual_discovery_link", language=language, page=pid, expected_query=expected_query)
            primary_target = proposal["final_primary"]["target_page"]
            if primary_target != pid and not self.edges[(language, pid, primary_target)]:
                self.issue("missing_primary_journey_destination", language=language, page=pid, target_page=primary_target)
        if pid == "25":
            self.audit_contact_prefill(doc, source_path, language)
        if pid == "24" and not main.xpath('.//*[@id="roi-model"]'):
            self.issue("missing_roi_model_anchor", language=language, page=pid, expected_id="roi-model")
        self.page_reports.append(row)

    def audit_routes(self):
        rows = []
        for language in self.languages:
            for route in self.proposal["closed_routes"]:
                checks = []
                for source, target in zip(route["path"], route["path"][1:]):
                    links = self.edges[(language, source, target)]
                    checks.append({"from": source, "to": target, "passed": bool(links), "hrefs": sorted({link["href"] for link in links})})
                    if not links:
                        self.issue("broken_closed_route_edge", language=language, route=route["name"], from_page=source, to_page=target)
                rows.append({"language": language, "name": route["name"], "path": route["path"],
                             "passed": all(check["passed"] for check in checks), "edges": checks})
        return rows

    def run(self):
        if len(self.pages) != 27 or set(self.languages) != {"DE", "EN"}:
            self.issue("unexpected_sitemap_scope", page_count=len(self.pages), languages=self.languages, expected="27 pages in DE and EN")
        for language in self.languages:
            for page in self.pages:
                self.audit_page(page, language)
        actual_files = {p.resolve() for language in self.languages for p in (self.html_root / language).glob("*.html")}
        if len(actual_files) != 54:
            self.issue("unexpected_html_page_count", expected=54, actual=len(actual_files))
        extra_files = sorted(str(path) for path in actual_files - set(self.expected_files))
        if extra_files:
            self.issue("extra_noncanonical_html_pages", files=extra_files)
        routes = self.audit_routes()
        language_rows = {}
        for language in self.languages:
            pages = [page for page in self.page_reports if page["language"] == language]
            links = [link for link in self.links if link["language"] == language]
            language_rows[language] = {"pages_checked": len(pages), "main_links_checked": len(links),
                                       "internal_links_checked": sum(link.get("internal", False) for link in links),
                                       "fragments_checked": sum(bool(link.get("fragment")) for link in links),
                                       "closed_routes_passed": sum(route["passed"] for route in routes if route["language"] == language),
                                       "detail_pages_with_loop_nav": sum(page.get("loop_nav_count", 0) > 0 for page in pages),
                                       "story_images_checked": sum(len(page.get("images", [])) for page in pages)}
        return {"revision_audited": 4, "checked_at_utc": datetime.now(timezone.utc).isoformat(),
                "status": "pass" if not self.issues else "needs_revision",
                "scope": "Static audit of actual delivered main-content hrefs, fragments, canonical journeys, contextual discovery, and image story metadata.",
                "inputs": {"html_root": str(self.html_root), "sitemap": str(self.args.sitemap), "proposal": str(self.args.proposal)},
                "expected_html_pages": 54, "html_pages_checked": len(self.page_reports),
                "languages": language_rows, "closed_routes": routes, "contact_prefill": self.contact_prefill,
                "pages": self.page_reports, "links": self.links, "issues": self.issues, "warnings": self.warnings,
                "local_script_sources_checked": sorted(self.script_sources_checked),
                "limits": ["No browser code is executed; dynamic behavior and field preservation need a rendered interaction check.",
                           "Metadata presence does not establish that a photograph depicts the stated project or a screenshot depicts the stated process stage.",
                           "External public demo availability, ROI arithmetic and outcome evidence are outside this link audit.",
                           "Header and footer navigation are excluded from proof of the main visitor journey."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html-root", type=Path, default=HERE / "html")
    parser.add_argument("--sitemap", type=Path, default=HERE / "sitemap.json")
    parser.add_argument("--proposal", type=Path, default=HERE / "journey-copy-proposal.json")
    parser.add_argument("--output", type=Path, default=HERE / "journey-link-audit.json")
    args = parser.parse_args()
    report = Auditor(args).run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": report["status"], "html_pages_checked": report["html_pages_checked"],
                      "issue_count": len(report["issues"]), "warning_count": len(report["warnings"]),
                      "languages": report["languages"], "output": str(args.output)}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
