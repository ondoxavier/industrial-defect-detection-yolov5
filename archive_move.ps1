$root='C:\Users\mon pc\OneDrive\Bureau\projet_model_deployment_yolo5'
$archive=Join-Path $root 'archive'
if(-not (Test-Path $archive)){ New-Item -ItemType Directory -Path $archive | Out-Null }
$items=@(
    "$root\\past",
    "$root\\segment-anything\\assets",
    "$root\\segment-anything\\demo",
    "$root\\segment-anything\\notebooks",
    "$root\\segment-anything\\segment_anything.egg-info"
)
foreach($i in $items){
    if(Test-Path $i){
        Move-Item -LiteralPath $i -Destination $archive -Force
        Write-Host "Moved: $i"
    } else {
        Write-Host "NotFound: $i"
    }
}
Write-Host "Done"
