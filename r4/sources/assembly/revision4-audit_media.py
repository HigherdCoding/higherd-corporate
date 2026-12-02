#!/usr/bin/env python3
"""Independently audit delivered Revision 4 HTML media and decoration removal.

Reads authored IMG elements and the eight homepage tab states, hashes delivered
files, and compares them with the unified source registry. The visual-loop
proposal supplies family overrides and documented representation-pair policy,
never delivered usage counts. Does not import or modify the builder, image plan,
registry, or HTML. Run only after the build completes.
"""
from __future__ import annotations

import argparse
import base64
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlparse

from lxml import html


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
NATIVE_ALIAS_GROUPS = [
    ["uc6report", "uc6projection"],
    ["register", "uc04_register"],
    ["bim", "uc04_review_b"],
    ["release", "uc04_release"],
    ["uc09_current_team", "wi_barometer"],
    ["railtile", "uc07_job_requirements"],
]
KNOWN_VISUAL_FAMILY_GROUPS = [
    # A photograph and its conceptual representation remain two uses of one
    # underlying scene, even when their file bytes and registry IDs differ.
    ["plant", "photo_plant"],
    ["service_team_planning", "service_team_review"],
]
BRAND_KINDS = {"logo", "client_logo", "brand", "brand_asset", "brand_mark", "signature"}
BRAND_ALT = re.compile(
    r"^(?:higherd(?:\s+logo)?|pwc|max bögl|transnet\s*bw|deutsche bahn|alstom|bew|"
    r"die autobahn|hays|vitena signature|vitena signatur)$", re.I
)
DECORATION_FAMILIES = ("fuchsia_blur", "purple_photo_circle", "violet_blur", "pale_violet_radial")


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def locale_value(value, language):
    if isinstance(value, dict):
        return value.get(language) or value.get(language.lower()) or value.get("EN") or value.get("en")
    return value


def source_path(record, language, registry_path):
    raw = record.get("path_" + language.lower()) or record.get("path_" + language)
    raw = raw or record.get("path") or record.get("local_path") or record.get("file")
    raw = locale_value(raw, language)
    if not raw:
        return None
    path = Path(raw)
    if path.is_absolute():
        return path
    for root in (registry_path.parent, BASE, BASE.parent):
        if (root / path).exists():
            return (root / path).resolve()
    return registry_path.parent / path


def is_retired(record):
    status = str(record.get("status") or record.get("publish_state") or "").lower()
    return bool(record.get("retired") or record.get("retired_alias") or record.get("alias_of")
                or record.get("superseded_by") or status in {"retired", "excluded", "deprecated"})


def decoration_family(element):
    cls = element.get("class", "")
    # A backdrop-blur card is not a blurred decorative blob. Match the actual
    # Tailwind blur utility token, rather than its substring in backdrop-blur.
    has_blur = any(token.startswith("blur-") for token in cls.split())
    if "bg-fuchsia-" in cls and has_blur:
        return "fuchsia_blur"
    if "bg-purple-500/20" in cls and "rounded-full" in cls:
        return "purple_photo_circle"
    if "bg-violet-" in cls and has_blur:
        return "violet_blur"
    if "radial-gradient" in cls and "237_233_254" in cls:
        return "pale_violet_radial"
    return None


def decoration_records(doc, page, language):
    result = []
    for element in doc.xpath("//main//*[@class]"):
        family = decoration_family(element)
        if family:
            result.append({"language": language, "page": page["id"], "slug": page["slug"],
                           "family": family, "class": element.get("class"),
                           "empty_element": len(element) == 0 and not element.text_content().strip(),
                           "xpath": doc.getroottree().getpath(element)})
    return result


class UnionFind:
    def __init__(self, keys):
        self.parent = {k: k for k in keys}

    def find(self, key):
        if key not in self.parent:
            self.parent[key] = key
        if self.parent[key] != key:
            self.parent[key] = self.find(self.parent[key])
        return self.parent[key]

    def union(self, keys):
        keys = list(keys)
        if keys:
            first = self.find(keys[0])
            for key in keys[1:]:
                self.parent[self.find(key)] = first


class Auditor:
    def __init__(self, args):
        self.args = args
        self.registry_doc = load_json(args.registry)
        self.assets = self.registry_doc.get("assets", self.registry_doc)
        self.sitemap = load_json(args.sitemap)
        self.pages = self.sitemap["pages"]
        self.languages = self.sitemap.get("languages", ["DE", "EN"])
        self.baseline = load_json(args.baseline)
        self.background_baseline = load_json(args.background_baseline)
        self.project_inventory = load_json(args.projects)
        self.expected_projects = self.project_inventory["assets"]
        self.visual_policy = load_json(args.proposal)
        self.family_overrides = self.visual_policy.get("family_overrides", {})
        self.documented_pairs = self.visual_policy.get("intentional_paired_representations", [])
        self.issues = []
        self.warnings = []
        self.placements = []
        self.excluded = []
        self.active_tab_presentations = []
        self.background_elements = []
        self.background_pages = []
        self.expected_hash = {}
        self.hash_to_ids = {lang: defaultdict(list) for lang in self.languages}
        self.hash_cache = {}
        self.path_cache = {}
        self.checked_html = []
        self.retired = {k for k, v in self.assets.items() if isinstance(v, dict) and is_retired(v)}
        for key in ("retired_aliases", "retired_asset_ids", "excluded_asset_ids"):
            extra = self.registry_doc.get(key, [])
            self.retired.update(extra.keys() if isinstance(extra, dict) else extra)
        self.baseline_brand_files = {
            Path(item.get("src", "")).name
            for item in self.baseline.get("excluded_unmarked_main_assets", [])
        }
        self.uf = UnionFind(self.assets)
        self.prepare_registry()

    def issue(self, code, **data):
        self.issues.append({"code": code, **data})

    def file_hash(self, path):
        path = Path(path).resolve()
        if path not in self.hash_cache:
            self.hash_cache[path] = sha256(path.read_bytes())
        return self.hash_cache[path]

    def prepare_registry(self):
        by_family = defaultdict(list)
        by_hash = defaultdict(list)
        for asset_id, record in self.assets.items():
            if not isinstance(record, dict):
                continue
            family = (self.family_overrides.get(asset_id) or record.get("visual_family_id")
                      or record.get("motif_family") or record.get("family_id"))
            if family:
                by_family[str(family)].append(asset_id)
            for language in self.languages:
                path = source_path(record, language, self.args.registry)
                self.path_cache[(asset_id, language)] = path
                if path and path.is_file():
                    digest = self.file_hash(path)
                    self.expected_hash[(asset_id, language)] = digest
                    self.hash_to_ids[language][digest].append(asset_id)
                    by_hash[digest].append(asset_id)
        for group in (list(by_family.values()) + list(by_hash.values())
                      + NATIVE_ALIAS_GROUPS + KNOWN_VISUAL_FAMILY_GROUPS):
            self.uf.union([a for a in group if a in self.assets])
        self.component_members = defaultdict(list)
        for asset_id in self.assets:
            self.component_members[self.uf.find(asset_id)].append(asset_id)
        self.family_ids = {}
        self.family_details = {}
        for root, members in self.component_members.items():
            declared = sorted({str(self.assets[a].get("visual_family_id") or self.assets[a].get("motif_family")
                                     or self.assets[a].get("family_id")) for a in members
                               if self.assets[a].get("visual_family_id") or self.assets[a].get("motif_family")
                               or self.assets[a].get("family_id")})
            preferred = sorted(a for a in members if a not in self.retired)
            overrides = sorted({self.family_overrides[a] for a in members if a in self.family_overrides})
            family = overrides[0] if overrides else (declared[0] if declared else (preferred or sorted(members))[0])
            # Do not let two disconnected components silently share a report key.
            if family in self.family_details:
                family += "::" + sorted(members)[0]
            self.family_details[family] = {"asset_ids": sorted(members), "declared_families": declared,
                                           "policy_family_overrides": overrides,
                                           "retired_aliases": sorted(set(members) & self.retired)}
            for asset_id in members:
                self.family_ids[asset_id] = family

    def delivered_file(self, raw_src, html_path):
        if raw_src.startswith("data:"):
            try:
                header, data = raw_src.split(",", 1)
                payload = base64.b64decode(data) if ";base64" in header else unquote(data).encode()
                return {"sha256": sha256(payload), "file": "inline:data", "exists": True}
            except Exception as exc:
                return {"sha256": None, "file": "inline:data", "exists": False, "error": str(exc)}
        parsed = urlparse(raw_src)
        if parsed.scheme and parsed.scheme != "file":
            return {"sha256": None, "file": raw_src, "exists": False, "error": "external image is not locally auditable"}
        if parsed.scheme == "file":
            path = Path(unquote(parsed.path))
        elif parsed.path.startswith("/"):
            path = self.args.html_root / unquote(parsed.path).lstrip("/")
        else:
            path = html_path.parent / unquote(parsed.path)
        path = path.resolve()
        return {"sha256": self.file_hash(path) if path.is_file() else None,
                "file": str(path), "exists": path.is_file()}

    def excluded_reason(self, element, raw_src):
        asset_id = element.get("data-source-asset")
        record = self.assets.get(asset_id, {})
        kind = str(record.get("kind", "")).lower()
        if kind in BRAND_KINDS or record.get("exclude_from_content_usage"):
            return "brand_or_signature_registry"
        alt = element.get("alt", "").strip()
        if BRAND_ALT.fullmatch(alt) or re.search(r"\b(?:logo|logotype|signature|signatur)\b", alt, re.I):
            return "brand_or_signature_alt"
        if Path(urlparse(raw_src).path).name in self.baseline_brand_files and not asset_id:
            return "brand_or_signature_known_baseline_file"
        return None

    def make_placement(self, element, raw_src, page, language, html_path, slot_type, role, panel=None, index=None):
        file_info = self.delivered_file(raw_src, html_path)
        declared_id = element.get("data-source-asset")
        matches = self.hash_to_ids[language].get(file_info["sha256"], [])
        active_matches = sorted(a for a in matches if a not in self.retired)
        asset_id = declared_id or (active_matches or sorted(matches) or [None])[0]
        record = self.assets.get(asset_id, {})
        family = self.family_ids.get(asset_id) or "unregistered:" + str(file_info["sha256"] or raw_src)
        result = {"language": language, "page": page["id"], "slug": page["slug"],
                  "role": role, "slot_type": slot_type, "tab_panel": panel, "tab_state_index": index,
                  "semantic_slot": "tab:" + panel + ":" + str(index) if slot_type == "tab_state" else "image:" + role,
                  "asset_id": asset_id, "declared_asset_id": declared_id,
                  "matching_active_asset_ids": active_matches, "kind": record.get("kind", "unknown"),
                  "visual_family_id": family, "src": raw_src, **file_info,
                  "alt": element.get("data-tab-alt") if slot_type == "tab_state" else element.get("alt"),
                  "xpath": element.getroottree().getpath(element),
                  "tab_label": " ".join(element.text_content().split()) if slot_type == "tab_state" else None}
        context = {"language": language, "page": page["id"], "role": role, "asset_id": asset_id}
        if not file_info["exists"]:
            self.issue("missing_or_external_delivered_image", **context, src=raw_src, error=file_info.get("error"))
        if not asset_id or asset_id not in self.assets:
            self.issue("unregistered_content_image", **context, src=raw_src)
        elif asset_id in self.retired:
            self.issue("rendered_retired_alias", **context)
        expected = self.expected_hash.get((asset_id, language))
        result["matches_registered_source_bytes"] = bool(expected and expected == file_info["sha256"])
        if asset_id in self.assets and not expected:
            self.issue("missing_registered_source_file", **context, source=str(self.path_cache.get((asset_id, language))))
        elif expected and expected != file_info["sha256"]:
            self.issue("delivered_image_differs_from_registered_source", **context,
                       expected_sha256=expected, actual_sha256=file_info["sha256"])
        if not result["alt"]:
            self.warnings.append({"code": "content_image_has_empty_alt", **context})
        return result

    def audit_page(self, page, language):
        html_path = self.args.html_root / language / (page["slug"] + ".html")
        if not html_path.is_file():
            self.issue("missing_html_page", language=language, page=page["id"], file=str(html_path))
            return
        doc = html.fromstring(html_path.read_bytes())
        self.checked_html.append(str(html_path))
        mains = doc.xpath("//main")
        if not mains:
            self.issue("missing_main_element", language=language, page=page["id"])
            return
        main = mains[0]
        panel_states = defaultdict(list)
        for index, button in enumerate(main.xpath('.//*[@data-tab-image]'), 1):
            panel = button.get("data-tab-panel") or button.get("aria-controls")
            if not panel:
                self.issue("tab_missing_panel", language=language, page=page["id"], index=index)
                panel = "unresolved-tab-panel"
            state = self.make_placement(button, button.get("data-tab-image", ""), page, language, html_path,
                                        "tab_state", "tab-state-" + str(index), panel, index)
            state["selected"] = button.get("aria-selected") == "true"
            panel_states[panel].append(state)
            self.placements.append(state)
        panel_ids = set(panel_states)
        for index, image in enumerate(main.xpath(".//img"), 1):
            src = image.get("src", "")
            role = image.get("data-media-role") or "unmarked-image-" + str(index)
            exclusion = self.excluded_reason(image, src)
            if exclusion:
                self.excluded.append({"language": language, "page": page["id"], "slug": page["slug"],
                                      "reason": exclusion, "src": src, "alt": image.get("alt"),
                                      "asset_id": image.get("data-source-asset")})
                continue
            panel = next((ancestor.get("id") for ancestor in image.iterancestors()
                          if ancestor.get("id") in panel_ids), None)
            if panel:
                actual = self.delivered_file(src, html_path)
                states = panel_states[panel]
                matched = [s for s in states if s["sha256"] == actual["sha256"]]
                selected = [s for s in states if s["selected"]]
                # Active IMG is a presentation of a tab state, never another image use.
                presentation = {"language": language, "page": page["id"], "panel": panel,
                                "role": role, "src": src, "sha256": actual["sha256"],
                                "matched_tab_roles": [s["role"] for s in matched],
                                "reason": "active image and tab state are the same semantic placement"}
                self.active_tab_presentations.append(presentation)
                if not matched:
                    self.issue("active_tab_image_matches_no_authored_state", **presentation)
                if len(selected) == 1 and actual["sha256"] != selected[0]["sha256"]:
                    self.issue("active_tab_image_does_not_match_selected_state", **presentation,
                               selected_role=selected[0]["role"])
                continue
            self.placements.append(self.make_placement(image, src, page, language, html_path, "image", role))
        if page["id"] == "01":
            total = sum(len(states) for states in panel_states.values())
            if total != 8:
                self.issue("unexpected_home_tab_state_count", language=language, expected=8, actual=total)
            for panel, states in panel_states.items():
                if len(states) != 4:
                    self.issue("unexpected_home_panel_state_count", language=language, panel=panel, expected=4, actual=len(states))
        current_bg = decoration_records(doc, page, language)
        self.background_elements.extend(current_bg)
        old_path = self.args.previous_html / language / (page["slug"] + ".html")
        previous_bg = []
        preserved_footer_classes = None
        if old_path.is_file():
            old_doc = html.fromstring(old_path.read_bytes())
            previous_bg = decoration_records(old_doc, page, language)
            def footer_classes(tree):
                return [e.get("class", "") for e in tree.xpath("//footer | //footer//*[@class]")]
            preserved_footer_classes = footer_classes(doc) == footer_classes(old_doc)
        self.background_pages.append({"language": language, "page": page["id"], "slug": page["slug"],
                                      "previous_count": len(previous_bg), "remaining_count": len(current_bg),
                                      "removed_count": len(previous_bg) - len(current_bg),
                                      "previous_by_family": dict(Counter(x["family"] for x in previous_bg)),
                                      "remaining_by_family": dict(Counter(x["family"] for x in current_bg)),
                                      "footer_classes_unchanged": preserved_footer_classes})

    @staticmethod
    def grouped_usage(placements, key):
        groups = defaultdict(list)
        for item in placements:
            groups[item[key]].append(item)
        result = []
        for group_key, items in groups.items():
            result.append({key: group_key, "count": len(items),
                           "asset_ids": sorted({x["asset_id"] for x in items if x["asset_id"]}),
                           "sha256_values": sorted({x["sha256"] for x in items if x["sha256"]}),
                           "visual_family_ids": sorted({x["visual_family_id"] for x in items}),
                           "kinds": sorted({x["kind"] for x in items}),
                           "pages": sorted({x["page"] for x in items}),
                           "placements": [{k: x[k] for k in ("page", "slug", "role", "slot_type", "tab_panel", "asset_id")} for x in items]})
        return sorted(result, key=lambda x: (-x["count"], str(x[key])))

    def project_coverage(self, placements, language):
        rows = []
        for asset_id, record in self.expected_projects.items():
            expected = self.expected_hash.get((asset_id, language))
            if not expected:
                path = source_path(record, language, self.args.projects)
                expected = self.file_hash(path) if path and path.is_file() else record.get("sha256")
            uses = [p for p in placements if p["asset_id"] == asset_id or (expected and p["sha256"] == expected)]
            rows.append({"asset_id": asset_id, "project": record.get("project"),
                         "visual_family_id": self.family_ids.get(asset_id, record.get("visual_family_id", asset_id)),
                         "expected_sha256": expected, "covered": bool(uses), "count": len(uses),
                         "direct_id_count": sum(p["asset_id"] == asset_id for p in uses),
                         "pages": sorted({p["page"] for p in uses}),
                         "roles": [{"page": p["page"], "role": p["role"], "actual_asset_id": p["asset_id"]} for p in uses]})
        missing = [row["asset_id"] for row in rows if not row["covered"]]
        if missing:
            self.issue("missing_project_asset_coverage", language=language, missing=missing)
        return {"expected_count": len(rows), "covered_count": len(rows) - len(missing),
                "expected_includes_family_pairs": True, "missing_asset_ids": missing, "assets": rows}

    def documented_representation_pair(self, page, placements):
        """Allow a purposeful pair, never a repeated file or a third family use.

        Documentation is an editorial interpretation of the pair; it does not
        establish that the concept is a measured condition, that the photograph
        is an outcome caused by Higherd, or that the captions render correctly.
        """
        asset_ids = {item["asset_id"] for item in placements}
        if (len(placements) != 2 or len(asset_ids) != 2
                or len({item["sha256"] for item in placements}) != 2):
            return None
        for pair in self.documented_pairs:
            if (str(pair.get("page")) == page and set(pair.get("assets", [])) == asset_ids
                    and str(pair.get("reason", "")).strip()):
                return pair
        return None

    def reports(self):
        language_reports = {}
        for language in self.languages:
            placements = [p for p in self.placements if p["language"] == language]
            hashes = self.grouped_usage(placements, "sha256")
            families = self.grouped_usage(placements, "visual_family_id")
            over_hash = [x for x in hashes if x["count"] > 2]
            over_family = [x for x in families if x["count"] > 2]
            for group in over_hash:
                self.issue("image_hash_used_more_than_twice", language=language, sha256=group["sha256"],
                           count=group["count"], assets=group["asset_ids"])
            for group in over_family:
                self.issue("visual_family_used_more_than_twice", language=language,
                           visual_family_id=group["visual_family_id"], count=group["count"], assets=group["asset_ids"])
            by_page_family = defaultdict(list)
            for p in placements:
                by_page_family[(p["page"], p["visual_family_id"])].append(p)
            within_page = []
            for (page, family), items in by_page_family.items():
                if len(items) <= 1:
                    continue
                pair = self.documented_representation_pair(page, items)
                row = {"page": page, "visual_family_id": family, "count": len(items),
                       "asset_ids": sorted({x["asset_id"] for x in items if x["asset_id"]}),
                       "roles": [x["role"] for x in items],
                       "documented_paired_representation": bool(pair),
                       "reason": pair.get("reason") if pair else None}
                within_page.append(row)
                if not pair:
                    self.issue("undocumented_duplicate_family_within_page", language=language, **row)
            previous = self.baseline["languages"].get(language, {})
            coverage = self.project_coverage(placements, language)
            language_reports[language] = {
                "content_slots": len(placements), "static_slots": sum(p["slot_type"] == "image" for p in placements),
                "tab_state_slots": sum(p["slot_type"] == "tab_state" for p in placements),
                "active_tab_images_counted_only_as_states": sum(p["language"] == language for p in self.active_tab_presentations),
                "unique_file_hashes": len(hashes), "unique_visual_families": len(families),
                "maximum_hash_uses": max((x["count"] for x in hashes), default=0),
                "maximum_family_uses": max((x["count"] for x in families), default=0),
                "images_over_twice": len(over_hash), "families_over_twice": len(over_family),
                "excess_hash_uses_above_twice": sum(x["count"] - 2 for x in over_hash),
                "excess_family_uses_above_twice": sum(x["count"] - 2 for x in over_family),
                "hash_usage": hashes, "family_usage": families, "duplicates_within_page": within_page,
                "documented_paired_representations": [p for p in within_page if p["documented_paired_representation"]],
                "undocumented_duplicates_within_page": [p for p in within_page if not p["documented_paired_representation"]],
                "project_coverage": coverage,
                "baseline_comparison": {"previous_content_slots": previous.get("content_slots"),
                                        "previous_unique_file_hashes": previous.get("unique_file_hashes"),
                                        "previous_images_over_twice": previous.get("images_over_twice"),
                                        "previous_excess_uses_above_twice": previous.get("excess_uses_above_twice")}}
        if len(self.expected_projects) != self.args.expected_projects:
            self.issue("unexpected_project_inventory_size", expected=self.args.expected_projects, actual=len(self.expected_projects))
        expected_pages = len(self.pages) * len(self.languages)
        if len(self.checked_html) != expected_pages or expected_pages != 54:
            self.issue("unexpected_html_page_count", expected=54, actual=len(self.checked_html), sitemap_expected=expected_pages)
        timestamp = datetime.now(timezone.utc).isoformat()
        media_report = {"revision_audited": 4, "checked_at_utc": timestamp,
                        "status": "pass" if not self.issues else "needs_revision",
                        "counting_policy": self.baseline["counting_policy"],
                        "family_policy": "Union registry visual_family_id/motif_family, explicit visual-loop family overrides, known source/representation pairs and native aliases, and identical source bytes. Count actual delivered placements, not unused registry records. Maximum two uses per family per language applies even to a documented same-page pair. Retired aliases are excluded from inventory expectations but any rendered retired alias is counted and flagged.",
                        "within_page_policy": "A same-page family pair is permitted only when the exact two different asset IDs are documented with a purpose in intentional_paired_representations. It remains two uses and is never interpreted as an achieved before/after result. No blanket prohibition of purposeful same-page pairs.",
                        "inputs": {"html_root": str(self.args.html_root), "registry": str(self.args.registry),
                                   "project_inventory": str(self.args.projects), "baseline": str(self.args.baseline),
                                   "visual_pair_policy": str(self.args.proposal)},
                        "html_pages_checked": len(self.checked_html), "expected_html_pages": 54,
                        "source_bytes_preserved": all(p["matches_registered_source_bytes"] for p in self.placements),
                        "languages": language_reports, "issues": self.issues, "warnings": self.warnings,
                        "native_alias_groups": NATIVE_ALIAS_GROUPS,
                        "known_visual_family_groups": KNOWN_VISUAL_FAMILY_GROUPS,
                        "family_overrides": self.family_overrides,
                        "intentional_pair_documentation": self.documented_pairs,
                        "family_registry": self.family_details,
                        "retired_registry_ids": sorted(self.retired), "excluded_brand_presentations": self.excluded,
                        "active_tab_presentations_not_double_counted": self.active_tab_presentations,
                        "placements": self.placements,
                        "limits": "The audit verifies delivered source bytes, usage and documented pair policy. It does not certify narrative accuracy, visible photo/concept labels, caption proximity, image framing, measured ROI or visual appearance; these require content and rendered-page review."}
        background_report = self.background_report(timestamp, media_report["source_bytes_preserved"])
        return media_report, background_report

    def background_report(self, timestamp, source_bytes_preserved):
        issues = []
        build_path = self.args.html_root.parent / "build-report.json"
        build_rows = load_json(build_path).get("pages", []) if build_path.exists() else []
        languages = {}
        for language in self.languages:
            expected = self.background_baseline["decorations_per_language"][language]
            expected_total = sum(expected.values())
            pages = [p for p in self.background_pages if p["language"] == language]
            previous = Counter()
            current = Counter()
            for page in pages:
                previous.update(page["previous_by_family"])
                current.update(page["remaining_by_family"])
            remaining = sum(current.values())
            removed = sum(previous.values()) - remaining
            builder_removed = sum(p.get("removed_decorations", 0) for p in build_rows if p.get("language") == language)
            if expected_total != 95:
                issues.append({"code": "unexpected_baseline_decoration_count", "language": language,
                               "expected": 95, "recorded": expected_total})
            if dict(previous) != {k: v for k, v in expected.items() if v}:
                issues.append({"code": "baseline_dom_differs_from_recommendation", "language": language,
                               "expected": expected, "observed": dict(previous)})
            if remaining:
                issues.append({"code": "decorative_elements_remain", "language": language, "count": remaining})
            if removed != 95:
                issues.append({"code": "unexpected_removed_decoration_count", "language": language,
                               "expected": 95, "actual": removed})
            # The builder counter measures its explicit neutralizer pass only.
            # Rebuilding a gallery or another parent can remove decorations
            # earlier. The independent before/after DOM is authoritative; a
            # partial instrumentation count must not turn a clean DOM into a
            # failure or excuse a remaining non-empty decorative element.
            counter_difference = removed - builder_removed if build_rows else None
            counter_status = ("not_reported" if not build_rows else
                              "matches_dom" if counter_difference == 0 else
                              "partial_pipeline_count" if counter_difference > 0 else
                              "exceeds_observed_dom_removals")
            footer_changed = [p["page"] for p in pages if p["footer_classes_unchanged"] is False]
            languages[language] = {"expected_removed": 95, "baseline_recommendation": expected,
                                   "baseline_dom_counts": {k: previous[k] for k in DECORATION_FAMILIES},
                                   "remaining_counts": {k: current[k] for k in DECORATION_FAMILIES},
                                   "removed_by_family": {k: previous[k] - current[k] for k in DECORATION_FAMILIES},
                                   "remaining_total": remaining, "removed_total": removed,
                                   "builder_report_removed_total": builder_removed if build_rows else None,
                                   "builder_counter_scope": "Explicit neutralizer pass only; other rebuild operations can remove decorations earlier.",
                                   "builder_counter_status": counter_status,
                                   "dom_removed_minus_builder_counter": counter_difference,
                                   "removal_verification_basis": "Original baseline DOM minus actual remaining decoration-family elements, including non-empty elements.",
                                   "footer_classes_unchanged": not footer_changed,
                                   "pages_with_changed_footer_classes": footer_changed}
        return {"revision_audited": 4, "checked_at_utc": timestamp,
                "status": "pass" if not issues else "needs_revision", "issues": issues,
                "finding": self.background_baseline["finding"],
                "counting_policy": "Scan actual empty and non-empty main-content elements matching the four specifically authorized decoration families. Verify the previous HTML DOM independently against the baseline recommendation. The actual remaining DOM must contain zero matching elements and the DOM removal delta must equal the original baseline. The builder's explicit neutralizer counter is diagnostic only because earlier gallery or section rebuilds can remove elements too.",
                "languages": languages, "remaining_elements": self.background_elements,
                "pages": self.background_pages,
                "source_image_bytes_preserved": source_bytes_preserved,
                "preserve_requirements": self.background_baseline["preserve"],
                "limits": "This is a DOM and source-byte audit. Responsive crop/readability and visual appearance require rendered-page inspection; the audit does not claim screenshot-level verification."}

    def run(self):
        for language in self.languages:
            for page in self.pages:
                self.audit_page(page, language)
        return self.reports()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html-root", type=Path, default=HERE / "html")
    parser.add_argument("--previous-html", type=Path, default=BASE / "revision2/html",
                        help="Original decoration baseline HTML; R2 contains the 95 removed elements per language.")
    parser.add_argument("--registry", type=Path, default=HERE / "service-product-media.json")
    parser.add_argument("--sitemap", type=Path, default=HERE / "sitemap.json")
    parser.add_argument("--projects", type=Path, default=HERE / "project-image-inventory.json")
    parser.add_argument("--baseline", type=Path, default=BASE / "revision3/image-usage-audit.json")
    parser.add_argument("--background-baseline", type=Path, default=BASE / "revision3/background-removal-recommendation.json")
    parser.add_argument("--proposal", type=Path, default=HERE / "visual-loop-proposal.json",
                        help="Read only documented pair allowances and family overrides, never usage totals.")
    parser.add_argument("--expected-projects", type=int, default=39)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    media, background = Auditor(args).run()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "image-usage-audit.json").write_text(json.dumps(media, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.output_dir / "background-removal-report.json").write_text(json.dumps(background, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"media_status": media["status"], "background_status": background["status"],
                      "html_pages": media["html_pages_checked"], "issues": len(media["issues"]),
                      "languages": {lang: {"slots": row["content_slots"], "unique_files": row["unique_file_hashes"],
                                            "unique_families": row["unique_visual_families"],
                                            "max_hash_uses": row["maximum_hash_uses"], "max_family_uses": row["maximum_family_uses"],
                                            "project_coverage": row["project_coverage"]["covered_count"],
                                            "removed_decorations": background["languages"][lang]["removed_total"]}
                                    for lang, row in media["languages"].items()}}, ensure_ascii=False, indent=2))
    return 0 if media["status"] == "pass" and background["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
