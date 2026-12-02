# Build AI Missy using its public Hosting configuration. Does not deploy.
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $config = Invoke-RestMethod "https://ai-missy-elderly-care-hybrid.web.app/__/firebase/init.json"
    if ($config.projectId -ne "ai-missy-elderly-care-hybrid") { throw "PROJECT_ID_MISMATCH" }
    $values = @{
        VITE_FIREBASE_API_KEY = $config.apiKey
        VITE_FIREBASE_APP_ID = $config.appId
        VITE_FIREBASE_PROJECT_ID = $config.projectId
        VITE_RECAPTCHA_ENTERPRISE_SITE_KEY = "6Le9nR8uAAAAAHYGfdxyOec-KIXSxQfEz1Y6UKAy"
        VITE_APPCHECK_LOCAL_DEBUG = "false"
    }
    $previous = @{}
    foreach ($name in $values.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name, "Process")
        [Environment]::SetEnvironmentVariable($name, $values[$name], "Process")
    }
    try {
        npm ci --ignore-scripts --no-audit --no-fund
        if ($LASTEXITCODE -ne 0) { throw "DEPENDENCIES_FAILED" }
        npm run build:ai
        if ($LASTEXITCODE -ne 0) { throw "AI_BUILD_FAILED" }
        Write-Host "CONFIGURED_BUILD=PASS; RUNTIME=NOT_TESTED; DEPLOYED=false"
    } finally {
        foreach ($name in $previous.Keys) {
            [Environment]::SetEnvironmentVariable($name, $previous[$name], "Process")
        }
    }
} finally { Pop-Location }
