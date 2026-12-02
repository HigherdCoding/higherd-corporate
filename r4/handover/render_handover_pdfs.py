#!/usr/bin/env python3
"""Render the delivered English Markdown guides as readable, linked PDFs."""
from pathlib import Path
import html
import re

import fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parent
PURPLE = colors.HexColor('#4f3fe8')
INK = colors.HexColor('#10182d')
MUTED = colors.HexColor('#4d5d72')
TABLE_PAD = 3

FONT = Path('/usr/share/fonts/truetype/dejavu')
for name, suffix in [('Body',''),('Body-Bold','-Bold'),('Body-Italic','-Oblique'),('Body-BoldItalic','-BoldOblique')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / ('DejaVuSans'+suffix+'.ttf'))))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Body-Bold',italic='Body-Italic',boldItalic='Body-BoldItalic')
pdfmetrics.registerFont(TTFont('Mono', str(FONT / 'DejaVuSansMono.ttf')))

STYLES = {
    'body': ParagraphStyle('body',fontName='Body',fontSize=9.0,leading=12.4,textColor=INK,spaceAfter=5,splitLongWords=True),
    'title': ParagraphStyle('title',fontName='Body-Bold',fontSize=20,leading=24,textColor=INK,spaceAfter=10),
    'h2': ParagraphStyle('h2',fontName='Body-Bold',fontSize=14,leading=18,textColor=PURPLE,spaceBefore=10,spaceAfter=9,keepWithNext=True),
    'h3': ParagraphStyle('h3',fontName='Body-Bold',fontSize=10.4,leading=14,textColor=INK,spaceBefore=9,spaceAfter=6,keepWithNext=True),
    'bullet': ParagraphStyle('bullet',fontName='Body',fontSize=9.0,leading=12.4,textColor=INK,leftIndent=12,firstLineIndent=-10,spaceAfter=4,splitLongWords=True),
    'cell': ParagraphStyle('cell',fontName='Body',fontSize=7.5,leading=10.3,textColor=INK,splitLongWords=True),
    'head': ParagraphStyle('head',fontName='Body-Bold',fontSize=7.5,leading=10.3,textColor=colors.white,splitLongWords=True),
}

def inline(text):
    text=text.replace('\u2011','-').replace('\u2013','-').replace('\u2014','-')
    tokens=[]
    def save(value):
        tokens.append(value)
        return f'ZZTOKEN{len(tokens)-1}ZZ'
    text=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',lambda m:save(f'<link href="{html.escape(m.group(2),quote=True)}" color="#4f3fe8"><u>{html.escape(m.group(1))}</u></link>'),text)
    text=re.sub(r'`([^`]+)`',lambda m:save('<font name="Mono" size="7.2">'+html.escape(m.group(1))+'</font>'),text)
    text=html.escape(text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    for i,token in enumerate(tokens):text=text.replace(f'ZZTOKEN{i}ZZ',token)
    return text

def footer(canvas,doc):
    canvas.saveState()
    w,h=A4
    canvas.setStrokeColor(colors.HexColor('#dce2eb'));canvas.setLineWidth(.5)
    canvas.line(42,h-32,w-42,h-32)
    canvas.setFont('Body-Bold',7);canvas.setFillColor(PURPLE)
    canvas.drawString(42,h-23,'HIGHERD / IMPLEMENTATION HANDOVER')
    canvas.setFont('Body',7);canvas.setFillColor(MUTED)
    canvas.drawString(42,25,'Revision 4; 1 December 2026; prepared for Eljon Enesi')
    canvas.drawRightString(w-42,25,str(doc.page))
    canvas.restoreState()

def table(rows,width):
    n=len(rows[0]); first=' '.join(rows[0]).lower()
    if n==3 and rows[0][0]=='ID':widths=[26,190,width-216]
    elif n==2:widths=[.28*width,.72*width]
    elif n==3:widths=[.24*width,.33*width,.43*width]
    elif n==4:widths=[.13*width,.42*width,.23*width,.22*width]
    else:widths=[width/n]*n
    data=[[Paragraph(inline(x.strip()),STYLES['head' if i==0 else 'cell']) for x in row] for i,row in enumerate(rows)]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),PURPLE),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
        ('TOPPADDING',(0,0),(-1,-1),TABLE_PAD),('BOTTOMPADDING',(0,0),(-1,-1),TABLE_PAD),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6fa')]),
        ('LINEBELOW',(0,0),(-1,0),.5,PURPLE),
        ('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#dfe5ed')),
    ]))
    return t

def render(source, explicit_sections=False):
    global TABLE_PAD
    TABLE_PAD = 3 if explicit_sections else 2.2
    dest=source.with_suffix('.pdf')
    doc=SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=47,bottomMargin=43,title=source.stem.replace('_',' '),author='Higherd',pageCompression=1)
    lines=source.read_text().splitlines(); story=[];i=0;section=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=lines[i].strip().strip('|').split('|')
                if not all(re.fullmatch(r'\s*:?-+:?\s*',x) for x in row):rows.append(row)
                i+=1
            story.extend([table(rows,A4[0]-84),Spacer(1,10)])
            continue
        if line.startswith('## '):
            section+=1
            if explicit_sections and section>1:story.append(PageBreak())
            story.append(Paragraph(inline(line[3:]),STYLES['h2']))
        elif line.startswith('### '):story.append(Paragraph(inline(line[4:]),STYLES['h3']))
        elif line.startswith('# '):story.append(Paragraph(inline(line[2:]),STYLES['title']))
        elif re.match(r'^(- |\d+\. )',line):
            prefix='• ' if line.startswith('- ') else re.match(r'^\d+\. ',line).group()
            body=line[2:] if line.startswith('- ') else line[len(prefix):]
            story.append(Paragraph(inline(prefix+body),STYLES['bullet']))
        else:
            p=[line]
            while i+1<len(lines) and lines[i+1].strip() and not re.match(r'^(#|\||- |\d+\. )',lines[i+1].strip()):i+=1;p.append(lines[i].strip())
            story.append(Paragraph(inline(' '.join(p)),STYLES['body']))
        i+=1
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    with fitz.open(dest) as pdf:
        assert all(len(p.get_text().strip())>100 for p in pdf)
        print(dest.name, 'pages',len(pdf),'bytes',dest.stat().st_size,'links',sum(len(p.get_links()) for p in pdf))
        qa=ROOT/'qa';qa.mkdir(exist_ok=True)
        for idx,page in enumerate(pdf):
            page.get_pixmap(matrix=fitz.Matrix(.85,.85),alpha=False).save(qa/(source.stem+f'-{idx+1:02d}.png'))
    return dest

if __name__=='__main__':
    render(ROOT/'Higherd_Website_Implementation_Instructions_EN.md',explicit_sections=True)
    render(ROOT/'Higherd_Figma_Links_EN.md')
