# Central configuration file to prevent "Magic Strings"
POWERSHELL_PATH = "powershell.exe"

# Thresholds
THROTTLING_FREQUENCY_THRESHOLD = 90.0
TOP_PROCESS_COUNT = 5
PRO_VERSION_PRICE_EUR = 1.99

# Debug Mode
DEBUG_MODE = True

# PowerShell Commands
CMD_CHECK_ADMIN = 'if (([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { exit 0 } else { exit 1 }'
CMD_THROTTLING_STANDARD = '$p = Get-CimInstance Win32_Processor; $c = 0; $m = 0; foreach ($i in $p) { $c += $i.CurrentClockSpeed; $m += $i.MaxClockSpeed }; if ($m -gt 0) { ([math]::Round(($c / $m) * 100, 2)).ToString([cultureinfo]::InvariantCulture) } else { "100.00" }'
CMD_TOP_PROCESSES = '$t1=[datetime]::UtcNow; $s1=Get-Process -ErrorAction SilentlyContinue; Start-Sleep -Milliseconds 500; $t2=[datetime]::UtcNow; $s2=Get-Process -ErrorAction SilentlyContinue; $t=($t2-$t1).TotalSeconds; $c=$env:NUMBER_OF_PROCESSORS; if(-not $c){{$c=1}}; $h=@{{}}; foreach($p in $s1){{$h[$p.Id.ToString()]=$p.CPU}}; $s2 | Select-Object Name, Id, WorkingSet64, @{{Name="CPUPct";Expression={{ $old=$h[$_.Id.ToString()]; if($null -ne $old -and $null -ne $_.CPU -and $t -gt 0){{ [double][math]::Max(0.0, (($_.CPU - $old) / $t) * 100.0 / $c) }} else {{ [double]0.0 }} }}}} | Sort-Object CPUPct, WorkingSet64 -Descending | Select-Object -First {count} | ForEach-Object {{ "$($_.Name)|$($_.Id)|$(([math]::Round($_.CPUPct, 2)).ToString([cultureinfo]::InvariantCulture))|$($_.WorkingSet64)" }}'
CMD_STORAGE_HEALTH = 'Get-PhysicalDisk | ForEach-Object { $id = $_.DeviceId; $stats = $_ | Get-StorageReliabilityCounter; "$($_.FriendlyName)|$($_.MediaType)|$($stats.Wear)|$($stats.Temperature)" }'
CMD_MEMORY_STATUS = 'Get-CimInstance CIM_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory | ForEach-Object { "$($_.TotalVisibleMemorySize)|$($_.FreePhysicalMemory)" }'
CMD_DEVICE_ERRORS = 'Get-CimInstance Win32_PnPEntity | Where-Object { $_.ConfigManagerErrorCode -ne 0 } | ForEach-Object { "$($_.Name)|$($_.ConfigManagerErrorCode)" }'
CMD_BACKGROUND_SERVICES = 'Get-Service | Where-Object { $_.Status -eq "Running" } | Select-Object -First 20 | ForEach-Object { "$($_.Name)|$($_.DisplayName)|$($_.Status)" }'
