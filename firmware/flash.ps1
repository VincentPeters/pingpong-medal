<#
.SYNOPSIS
  Compile + flash a KdG IoT ping-pong medal (ATtiny1616) over SerialUPDI.

.DESCRIPTION
  Two supported programmers (-Programmer):

  jtag2updi (DEFAULT) -- an Arduino Uno running the jtag2updi sketch:
    Arduino D6  --[4.7k ohm]-- J1 UPDI
    Arduino GND -------------- J1 GND
    Arduino 5V  -------------- J1 VCC    (leave the CR2032 OUT while flashing)
    5V is in-spec for the ATtiny1616 (1.8-5.5V) and the 470R/yellow LEDs draw
    only ~6mA at 5V; matching programmer/target voltage = reliable UPDI comms.

  serialupdi -- a 3.3V USB-serial adapter (NOT 5V):
    J1 UPDI  --+----------------- adapter RX
               +--[4.7k ohm]----- adapter TX
    J1 GND  ------------------- adapter GND
    J1 VCC  ------------------- adapter 3V3   (CR2032 OUT while flashing)

.EXAMPLE
  .\flash.ps1 -Port COM3 -BurnFuses        # FIRST time on a fresh chip (sets fuses)
.EXAMPLE
  .\flash.ps1 -Port COM3 -Rank 1           # normal flash, medal shows 1 victory pulse
.EXAMPLE
  .\flash.ps1 -Port COM3 -Test             # wiring self-test (each LED in turn)
#>
param(
    [Parameter(Mandatory = $true)][string]$Port,
    [ValidateRange(0, 5)][int]$Rank = 1,
    [ValidateSet('jtag2updi', 'serialupdi')][string]$Programmer = 'jtag2updi',
    [switch]$Test,
    [switch]$BurnFuses
)
$ErrorActionPreference = "Stop"
$fqbn   = "megaTinyCore:megaavr:atxy6:chip=1616,clock=10internal"
$sketch = Join-Path $PSScriptRoot "medal"
$bt     = if ($Test) { 1 } else { 0 }
$flags  = "build.extra_flags=-DRANK=$Rank -DBLINK_TEST=$bt"

if ($BurnFuses) {
    Write-Host "Setting fuses (10MHz internal, BOD) on $Port via $Programmer ..." -ForegroundColor Cyan
    arduino-cli burn-bootloader --fqbn $fqbn --programmer $Programmer -p $Port
    if ($LASTEXITCODE -ne 0) { throw "burn-bootloader failed" }
}

Write-Host "Compiling + uploading (RANK=$Rank, BLINK_TEST=$bt) to $Port via $Programmer ..." -ForegroundColor Cyan
arduino-cli compile --fqbn $fqbn --build-property $flags `
    --upload --programmer $Programmer -p $Port $sketch
if ($LASTEXITCODE -ne 0) { throw "flash failed - check wiring / COM port / 3.3V power" }

Write-Host "OK - medal flashed (RANK=$Rank, test=$bt)." -ForegroundColor Green
