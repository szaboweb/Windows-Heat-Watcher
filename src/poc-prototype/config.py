# Central configuration file to prevent "Magic Strings"
POWERSHELL_PATH = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"

# Thresholds
THROTTLING_FREQUENCY_THRESHOLD = 90.0
TOP_PROCESS_COUNT = 5
PRO_VERSION_PRICE_EUR = 1.99

# PowerShell Commands
CMD_CHECK_ADMIN = "net session"
CMD_THROTTLING_STANDARD = 'Get-Counter "\\Processor Information(_Total)\\% of Maximum Frequency" | Select-Object -ExpandProperty CounterSamples | ForEach-Object { $_.CookedValue }'
CMD_TOP_PROCESSES = 'Get-Process | Sort-Object CPU -Descending | Select-Object -First {count} | ForEach-Object {{ "$($_.Name)|$($_.Id)|$($_.CPU)|$($_.WorkingSet64)" }}'
CMD_STORAGE_HEALTH = 'Get-PhysicalDisk | ForEach-Object { $id = $_.DeviceId; $stats = $_ | Get-StorageReliabilityCounter; "$($_.FriendlyName)|$($_.MediaType)|$($stats.Wear)|$($stats.Temperature)" }'
CMD_MEMORY_STATUS = 'Get-CimInstance CIM_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory | ForEach-Object { "$($_.TotalVisibleMemorySize)|$($_.FreePhysicalMemory)" }'
CMD_DEVICE_ERRORS = 'Get-CimInstance Win32_PnPEntity | Where-Object { $_.ConfigManagerErrorCode -ne 0 } | ForEach-Object { "$($_.Name)|$($_.ConfigManagerErrorCode)" }'
CMD_BACKGROUND_SERVICES = 'Get-Service | Where-Object { $_.Status -eq "Running" } | Select-Object -First 20 | ForEach-Object { "$($_.Name)|$($_.DisplayName)|$($_.Status)" }'
