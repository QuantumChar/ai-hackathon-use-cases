using Azure;
using Azure.Search.Documents;
using AzureSearchUploader.Services;
using Microsoft.Extensions.Configuration;

Console.WriteLine("===========================================");
Console.WriteLine("  Washington Training - Document Uploader");
Console.WriteLine("  Training only; verify sources before use.");
Console.WriteLine("===========================================");
Console.WriteLine();

// Load configuration
var config = new ConfigurationBuilder()
    .SetBasePath(Directory.GetCurrentDirectory())
    .AddJsonFile("appsettings.json", optional: false)
    .AddEnvironmentVariables()
    .Build();

var endpoint = config["SearchConfiguration:Endpoint"];
var apiKey = config["SearchConfiguration:ApiKey"];
var indexName = config["SearchConfiguration:IndexName"] ?? "citizen-services";

if (string.IsNullOrEmpty(endpoint) || string.IsNullOrEmpty(apiKey))
{
    Console.WriteLine("ERROR: Azure AI Search configuration is missing.");
    Console.WriteLine("Please set SearchConfiguration:Endpoint and SearchConfiguration:ApiKey in appsettings.json");
    Console.WriteLine();
    Console.WriteLine("For demo mode without Azure, the sample data is shown below:");
    await ShowSampleDataAsync();
    return 1;
}

// Initialize search client
var searchClient = new SearchClient(new Uri(endpoint), indexName, new AzureKeyCredential(apiKey));
var uploadService = new DocumentUploadService(searchClient);

// Find data files
var dataPath = Path.Combine(Directory.GetCurrentDirectory(), "Data");
if (!Directory.Exists(dataPath))
{
    Console.WriteLine($"Data directory not found: {dataPath}");
    Console.WriteLine("Creating sample data...");
    await CreateSampleDataAsync(dataPath);
}

var jsonFiles = Directory.GetFiles(dataPath, "*.json");
if (jsonFiles.Length == 0)
{
    Console.WriteLine("No JSON files found in Data directory.");
    Console.WriteLine("Creating sample data...");
    await CreateSampleDataAsync(dataPath);
    jsonFiles = Directory.GetFiles(dataPath, "*.json");
}

Console.WriteLine($"Found {jsonFiles.Length} data file(s):");
foreach (var file in jsonFiles)
{
    Console.WriteLine($"  - {Path.GetFileName(file)}");
}
Console.WriteLine();

// Process each file
var totalResult = new AzureSearchUploader.Models.UploadResult();

foreach (var file in jsonFiles)
{
    Console.WriteLine($"Processing: {Path.GetFileName(file)}");

    try
    {
        var documents = await uploadService.LoadDocumentsFromFileAsync(file);
        Console.WriteLine($"  Loaded {documents.Count} documents");

        var result = await uploadService.UploadDocumentsAsync(documents);

        totalResult.TotalDocuments += result.TotalDocuments;
        totalResult.SuccessCount += result.SuccessCount;
        totalResult.FailedCount += result.FailedCount;
        totalResult.Errors.AddRange(result.Errors);
        totalResult.DurationMs += result.DurationMs;

        Console.WriteLine($"  Uploaded: {result.SuccessCount} success, {result.FailedCount} failed");
    }
    catch (Exception ex)
    {
        Console.WriteLine($"  ERROR: {ex.Message}");
    }

    Console.WriteLine();
}

// Summary
Console.WriteLine("===========================================");
Console.WriteLine("               UPLOAD SUMMARY              ");
Console.WriteLine("===========================================");
Console.WriteLine($"Total documents: {totalResult.TotalDocuments}");
Console.WriteLine($"Successful:      {totalResult.SuccessCount}");
Console.WriteLine($"Failed:          {totalResult.FailedCount}");
Console.WriteLine($"Duration:        {totalResult.DurationMs}ms");

if (totalResult.Errors.Count > 0)
{
    Console.WriteLine();
    Console.WriteLine("Errors:");
    foreach (var error in totalResult.Errors.Take(10))
    {
        Console.WriteLine($"  - {error.DocumentId}: {error.ErrorMessage}");
    }
    if (totalResult.Errors.Count > 10)
    {
        Console.WriteLine($"  ... and {totalResult.Errors.Count - 10} more errors");
    }
}

return totalResult.FailedCount > 0 ? 1 : 0;

static Task ShowSampleDataAsync()
{
    Console.WriteLine("Training example: Washington driver license renewal");
    Console.WriteLine("https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license");
    return Task.CompletedTask;
}

static async Task CreateSampleDataAsync(string dataPath)
{
    Directory.CreateDirectory(dataPath);
    var trainingData = """
    [
      {
        "id": "wa-dol-001",
        "title": "Renew a Washington driver license",
        "content": "Consult the Washington Department of Licensing for current renewal information.",
        "category": "Transportation",
        "tags": ["driver", "license", "renewal"],
        "url": "https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license"
      },
      {
        "id": "wa-dshs-001",
        "title": "Washington Basic Food",
        "content": "Consult DSHS for current Basic Food program and application information.",
        "category": "Benefits",
        "tags": ["food", "SNAP", "benefits"],
        "url": "https://www.dshs.wa.gov/family-food-and-housing-services/food-assistance/basic-food-benefits"
      },
      {
        "id": "wa-hca-001",
        "title": "Washington Apple Health",
        "content": "Consult the Health Care Authority for current Apple Health information.",
        "category": "Health",
        "tags": ["health", "coverage", "Apple Health"],
        "url": "https://www.hca.wa.gov/free-or-low-cost-health-care/apply-or-renew-coverage"
      }
    ]
    """;
    await File.WriteAllTextAsync(Path.Combine(dataPath, "wa-training-services.json"), trainingData);
    Console.WriteLine("Washington training data file created.");
}
