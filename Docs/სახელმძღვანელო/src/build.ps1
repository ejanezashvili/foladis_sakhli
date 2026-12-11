# Build a manual: node writes the docx, Word fills the table of contents and saves the PDF next to it.
#   powershell -File build.ps1 tasks "დავალებების მართვა - სახელმძღვანელო"
param([string]$Topic, [string]$Name)
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$out = Split-Path $src -Parent
$docx = Join-Path $out "$Name.docx"
$pdf = Join-Path $out "$Name.pdf"
node (Join-Path $src "$Topic\guide_doc.js") $docx
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    Write-Output "opening"
    $d = $word.Documents.Open($docx, $false, $false, $false)
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    Write-Output "toc done"
    $tmp = Join-Path $env:TEMP 'sh_manual_build.docx'
    Write-Output 'saving'
    $d.SaveAs2([string]$tmp, 16)
    Write-Output 'pdf'
    $tmpPdf = Join-Path $env:TEMP 'sh_manual_build.pdf'
    $d.SaveAs2([string]$tmpPdf, 17)
    $d.Close()
    Copy-Item $tmp $docx -Force
    Copy-Item $tmpPdf $pdf -Force
} finally { $word.Quit() }
Write-Output "built: $docx / $pdf"
