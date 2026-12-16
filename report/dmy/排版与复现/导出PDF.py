"""用独立隐藏的 Microsoft Word 实例将本目录上一级的报告只读导出为 PDF。需 Windows 和 pywin32。"""
from pathlib import Path
import win32com.client
import pythoncom
d=Path(__file__).resolve().parents[1]
p=d/'通用机器学习势在固态电解质锂离子扩散模拟中的基准评测.docx'
pdf=p.with_suffix('.pdf')
assert p.is_file() and not p.is_symlink()
if pdf.exists() and (pdf.is_symlink() or not pdf.is_file()):raise ValueError(pdf)
pythoncom.CoInitialize()
app=None;doc=None
try:
    app=win32com.client.DispatchEx("Word.Application")
    app.Visible=False
    app.DisplayAlerts=0
    app.AutomationSecurity=3
    doc=app.Documents.Open(FileName=str(p),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,Visible=False,OpenAndRepair=False,NoEncodingDialog=True)
    doc.Repaginate()
    print('pages',doc.ComputeStatistics(2),'citations',doc.Footnotes.Count,'tables',doc.Tables.Count,'figures',doc.InlineShapes.Count,flush=True)
    doc.ExportAsFixedFormat(OutputFileName=str(pdf),ExportFormat=17,OpenAfterExport=False,OptimizeFor=0,Range=0,Item=0,IncludeDocProps=True,KeepIRM=False,CreateBookmarks=1,DocStructureTags=True,BitmapMissingFonts=True,UseISO19005_1=False)
    print(pdf,pdf.stat().st_size)
finally:
    if doc is not None:doc.Close(SaveChanges=0)
    if app is not None:app.Quit(SaveChanges=0)
    pythoncom.CoUninitialize()
