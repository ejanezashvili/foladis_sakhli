param([string]$Docx)
$w = New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
try { $d=$w.Documents.Open($Docx,$false,$true,$false); $t=Join-Path $env:TEMP 'sh_m.pdf'; $d.SaveAs2([string]$t,17); $d.Close(0); Copy-Item $t ([IO.Path]::ChangeExtension($Docx,'.pdf')) -Force } finally { $w.Quit() }
'pdf ok'
