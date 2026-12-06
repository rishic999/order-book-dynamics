"""Render the tracked Markdown research report as a paginated PDF."""
from html import escape
from pathlib import Path
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether

REPO=Path(__file__).resolve().parents[3]
REPORT=REPO/'docs'/'fomc_event_study.md'
OUTPUT=REPORT.with_suffix('.pdf')
FONTS=Path('C:/Windows/Fonts')
if (FONTS/'arial.ttf').exists():
    pdfmetrics.registerFont(TTFont('ReportSans',str(FONTS/'arial.ttf')))
    pdfmetrics.registerFont(TTFont('ReportSans-Bold',str(FONTS/'arialbd.ttf')))
    pdfmetrics.registerFont(TTFont('ReportSans-Italic',str(FONTS/'ariali.ttf')))
    pdfmetrics.registerFontFamily('ReportSans',normal='ReportSans',bold='ReportSans-Bold',italic='ReportSans-Italic')
    FONT='ReportSans'
else:
    FONT='Helvetica'

NAVY=colors.HexColor('#10243A'); MUTED=colors.HexColor('#526A7B'); TEAL=colors.HexColor('#147F79')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle',fontName=FONT,fontSize=22,leading=27,textColor=NAVY,spaceAfter=9,keepWithNext=True))
styles.add(ParagraphStyle(name='ReportSubtitle',fontName=FONT,fontSize=13,leading=17,textColor=MUTED,spaceAfter=8,keepWithNext=True))
styles.add(ParagraphStyle(name='ReportHeading',fontName=FONT,fontSize=14,leading=18,textColor=NAVY,spaceBefore=15,spaceAfter=6,keepWithNext=True))
styles.add(ParagraphStyle(name='ReportSubheading',fontName=FONT,fontSize=11.5,leading=15,textColor=TEAL,spaceBefore=10,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='ReportBody',fontName=FONT,fontSize=9.7,leading=14.3,textColor=NAVY,spaceAfter=7,allowWidows=0,allowOrphans=0))
styles.add(ParagraphStyle(name='ReportBullet',parent=styles['ReportBody'],leftIndent=13,firstLineIndent=-9,spaceAfter=5))
styles.add(ParagraphStyle(name='ReportCaption',fontName=FONT,fontSize=8.3,leading=11,textColor=MUTED,spaceBefore=4,spaceAfter=10))
styles.add(ParagraphStyle(name='ReportCell',fontName=FONT,fontSize=8.1,leading=10.5,textColor=NAVY))
styles.add(ParagraphStyle(name='ReportCellHead',parent=styles['ReportCell'],textColor=colors.white))


def inline(s):
    s=s.replace('–','-').replace('−','-').replace('—','-').replace('‑','-')
    s=escape(s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#147F79">\1</link>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`([^`]+)`',r'<font name="Courier" size="8.7">\1</font>',s)
    if s.startswith('*') and s.endswith('*'): s='<i>'+s[1:-1]+'</i>'
    return s


def table(lines,width):
    data=[[x.strip() for x in line.strip().strip('|').split('|')] for line in lines]
    data=[data[0]]+data[2:]
    cols=max(len(row) for row in data)
    lengths=[max(len(row[i]) for row in data) for i in range(cols)]
    weights=[max(8,min(n,32))**.8 for n in lengths]; widths=[width*x/sum(weights) for x in weights]
    cells=[[Paragraph(inline(c),styles['ReportCellHead' if r==0 else 'ReportCell']) for c in row]
           for r,row in enumerate(data)]
    obj=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    obj.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),
        ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F2F6F7')]),
        ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#C4D4DA'))]))
    return obj


def page(canvas,doc):
    canvas.saveState(); w,h=doc.pagesize
    canvas.setStrokeColor(colors.HexColor('#CAD8DC'));canvas.line(doc.leftMargin,43,w-doc.rightMargin,43)
    canvas.setFont(FONT,8);canvas.setFillColor(MUTED)
    canvas.drawString(doc.leftMargin,29,'FOMC announcements and cross-market relationships')
    canvas.drawRightString(w-doc.rightMargin,29,str(doc.page));canvas.restoreState()


def main():
    text=REPORT.read_text(encoding='utf-8').splitlines()
    doc=SimpleDocTemplate(str(OUTPUT),pagesize=(8.5*inch,11*inch),leftMargin=52,rightMargin=52,
                          topMargin=45,bottomMargin=58,title='FOMC announcements and cross-market relationships')
    width=8.5*inch-104; story=[]; i=0; first_h2=True
    while i<len(text):
        line=text[i].strip()
        if not line: i+=1;continue
        if line.startswith('# '): story.append(Paragraph(inline(line[2:]),styles['ReportTitle']));i+=1;continue
        if line.startswith('## '):
            style='ReportSubtitle' if first_h2 else 'ReportHeading'; first_h2=False
            story.append(Paragraph(inline(line[3:]),styles[style]));i+=1;continue
        if line.startswith('### '): story.append(Paragraph(inline(line[4:]),styles['ReportSubheading']));i+=1;continue
        if line.startswith('|'):
            block=[]
            while i<len(text) and text[i].strip().startswith('|'):block.append(text[i].strip());i+=1
            story.extend([table(block,width),Spacer(1,8)]);continue
        match=re.match(r'!\[([^]]*)\]\(([^)]+)\)',line)
        if match:
            path=(REPORT.parent/match.group(2)).resolve();img=Image(str(path));scale=min(width/img.imageWidth,3.6*inch/img.imageHeight)
            img.drawWidth=img.imageWidth*scale;img.drawHeight=img.imageHeight*scale
            caption=[]
            if i+2<len(text) and text[i+2].strip().startswith('*Figure'):
                caption=[Paragraph(inline(text[i+2].strip()),styles['ReportCaption'])];i+=2
            story.append(KeepTogether([img,*caption]));i+=1;continue
        if line.startswith('- '): story.append(Paragraph('&#8226; '+inline(line[2:]),styles['ReportBullet']));i+=1;continue
        if re.match(r'^\d+\. ',line): story.append(Paragraph(inline(line),styles['ReportBody']));i+=1;continue
        story.append(Paragraph(inline(line),styles['ReportBody']));i+=1
    doc.build(story,onFirstPage=page,onLaterPages=page)
    print(f'Created {OUTPUT}')


if __name__=='__main__':main()
