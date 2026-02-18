param(
    [string]$BaseUrl = "http://localhost:8000",
    [switch]$HtmlReport
)

$collection = "docs/postman/prompt-engineering-system.postman_collection.json"

if ($HtmlReport) {
    $reporters = "cli,htmlextra"
    newman run $collection --env-var "baseUrl=$BaseUrl" -r $reporters --reporter-htmlextra-export "newman-report.html"
}
else {
    newman run $collection --env-var "baseUrl=$BaseUrl"
}
