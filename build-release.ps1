# Build des APK release signés avec ta clé (pas la clé debug).
# Le mot de passe est demandé ici, jamais stocké dans un fichier.
$ErrorActionPreference = "Stop"
$keystore = "C:\Users\lucas\.android-keys\budgestion-upload.jks"
if (-not (Test-Path $keystore)) { throw "Keystore introuvable : $keystore" }

$secure = Read-Host "Mot de passe du keystore" -AsSecureString
$plain  = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
            [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))
try {
    $env:FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD = $plain
    $env:PYTHONUTF8 = "1"
    & "C:\Users\lucas\AppData\Local\Python\pythoncore-3.14-64\Scripts\flet.exe" build apk --split-per-abi
}
finally {
    Remove-Item Env:FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD -ErrorAction SilentlyContinue
}
