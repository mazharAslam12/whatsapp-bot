Write-Host "Starting WhatsApp Bot Dashboard with Python 3.12.10..." -ForegroundColor Green
Write-Host ""
py -3.12 dashboard.py
Write-Host ""
Write-Host "Press any key to continue..."
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')