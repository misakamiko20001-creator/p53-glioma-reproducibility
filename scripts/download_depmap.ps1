
$dir = 'I:\Deepseek\生信纯AI分析\_内部过程\inputs\depmap24q2'
$log = 'I:\Deepseek\生信纯AI分析\_内部过程\logs\depmap_download.log'
$files = @(
  @{n='Model.csv';                     u='https://ndownloader.figshare.com/files/46489732'},
  @{n='OmicsSomaticMutations.csv';     u='https://ndownloader.figshare.com/files/46500367'},
  @{n='CRISPRGeneEffect.csv';          u='https://ndownloader.figshare.com/files/46489063'}
)
foreach ($f in $files) {
  $out = Join-Path $dir $f.n
  if ((Test-Path $out) -and ((Get-Item $out).Length -gt 1000)) { "skip $($f.n) exists"; continue }
  "start $($f.n) $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
  & curl.exe -L --retry 3 --retry-delay 5 -C - -o $out $f.u 2>&1 | Out-File -Append -Encoding utf8 $log
  $sz = if (Test-Path $out) { [math]::Round((Get-Item $out).Length/1MB,1) } else { 0 }
  "done $($f.n) $sz MB $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
}
"ALL DONE" | Out-File -Append -Encoding utf8 $log
