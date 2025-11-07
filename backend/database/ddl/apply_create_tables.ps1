param(
  [string]$ContainerName = "postgres_container",
  [string]$DbName = "my_database",
  [string]$DbUser = "postgres",
  [string]$SqlFile = "./backend/database/ddl/create_tables.sql"
)

# Ensure file exists
if (-not (Test-Path -Path $SqlFile)) {
  Write-Error "SQL file not found: $SqlFile"
  exit 1
}

$basename = [System.IO.Path]::GetFileName($SqlFile)
$dest = "/tmp/$basename"

Write-Host "Copying $SqlFile -> ${ContainerName}:$dest"
docker cp $SqlFile "${ContainerName}:$dest"

Write-Host "Executing SQL inside container $ContainerName (db=$DbName user=$DbUser)"
# Run psql inside container; assumes psql is available in image and env vars allow auth
docker exec -i $ContainerName psql -U $DbUser -d $DbName -f $dest

if ($LASTEXITCODE -ne 0) {
  Write-Error "psql returned exit code $LASTEXITCODE"
  exit $LASTEXITCODE
}

Write-Host "DDL applied successfully."