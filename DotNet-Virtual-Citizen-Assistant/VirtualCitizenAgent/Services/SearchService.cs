using System.Diagnostics;
using Azure;
using Azure.Search.Documents;
using Azure.Search.Documents.Models;
using Microsoft.Extensions.Options;
using VirtualCitizenAgent.Configuration;
using VirtualCitizenAgent.Models;

namespace VirtualCitizenAgent.Services;

/// <summary>
/// Search service implementation using Azure AI Search.
/// </summary>
public class SearchService : ISearchService
{
    private readonly SearchClient? _searchClient;
    private readonly SearchConfiguration _config;
    private readonly ILogger<SearchService> _logger;
    private readonly bool _useMock;

    // Mock data for offline development
    private static readonly List<Document> MockDocuments =
    [
        new()
        {
            Id = "doc-001",
            Title = "Renew a Washington driver license",
            Content = "Consult the Washington Department of Licensing for current driver license renewal options and requirements.",
            Summary = "Washington driver license renewal information",
            Category = "Transportation",
            SubCategory = "Driver Licensing",
            Tags = ["driver", "license", "renewal", "DOL"],
            Url = "https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-002",
            Title = "Washington business licensing",
            Content = "Consult the Washington Department of Revenue for current business license application guidance. Local requirements can vary.",
            Summary = "Washington business license information",
            Category = "Business",
            SubCategory = "Licensing",
            Tags = ["business", "license", "permit", "startup"],
            Url = "https://dor.wa.gov/open-business/apply-business-license",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-003",
            Title = "Washington housing information",
            Content = "Consult the Washington Department of Commerce for housing resources. Local programs and requirements vary.",
            Summary = "Washington housing resources",
            Category = "Housing",
            SubCategory = "Affordable Housing",
            Tags = ["housing", "affordable", "assistance"],
            Url = "https://www.commerce.wa.gov/housing/",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-004",
            Title = "Washington Basic Food",
            Content = "Consult DSHS for current Basic Food program and application information.",
            Summary = "Washington Basic Food information",
            Category = "Benefits",
            SubCategory = "Food Assistance",
            Tags = ["food", "Basic Food", "SNAP", "benefits"],
            Url = "https://www.dshs.wa.gov/family-food-and-housing-services/food-assistance/basic-food-benefits",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-005",
            Title = "Washington Apple Health",
            Content = "Consult the Washington Health Care Authority for current Apple Health application and renewal information.",
            Summary = "Washington Apple Health information",
            Category = "Health",
            SubCategory = "Insurance",
            Tags = ["health", "insurance", "medicaid", "enrollment"],
            Url = "https://www.hca.wa.gov/free-or-low-cost-health-care/apply-or-renew-coverage",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-006",
            Title = "Washington unemployment benefits",
            Content = "Consult the Washington Employment Security Department for current unemployment benefits application guidance.",
            Summary = "Washington unemployment benefits information",
            Category = "Benefits",
            SubCategory = "Employment",
            Tags = ["unemployment", "employment", "benefits", "ESD"],
            Url = "https://esd.wa.gov/get-financial-help/unemployment-benefits/applying-unemployment-benefits",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-007",
            Title = "Washington emergency alerts",
            Content = "For official alert information, consult Washington Emergency Management. This training prototype is not an emergency service.",
            Summary = "Washington emergency alert information",
            Category = "Safety",
            SubCategory = "Alerts",
            Tags = ["emergency", "alerts", "safety"],
            Url = "https://mil.wa.gov/alerts",
            Status = DocumentStatus.Active
        },
        new()
        {
            Id = "doc-008",
            Title = "Local parking permit questions",
            Content = "Parking rules may vary by location. Consult the relevant city or county's official website for current information.",
            Summary = "Parking information depends on local rules",
            Category = "Transportation",
            SubCategory = "Parking",
            Tags = ["parking", "permit", "local"],
            Status = DocumentStatus.Active
        }
    ];

    public SearchService(IOptions<SearchConfiguration> config, ILogger<SearchService> logger)
    {
        _config = config.Value;
        _logger = logger;
        _useMock = _config.UseMockService || string.IsNullOrEmpty(_config.Endpoint);

        if (!_useMock)
        {
            var credential = new AzureKeyCredential(_config.ApiKey);
            _searchClient = new SearchClient(new Uri(_config.Endpoint), _config.IndexName, credential);
        }
    }

    public async Task<SearchResponse> SearchAsync(SearchQuery query, CancellationToken cancellationToken = default)
    {
        return query.Mode switch
        {
            Models.SearchMode.Keyword => await KeywordSearchAsync(query.Query, query.Top, query.Category, cancellationToken),
            Models.SearchMode.Semantic => await SemanticSearchAsync(query.Query, query.Top, query.Category, cancellationToken),
            Models.SearchMode.Hybrid => await HybridSearchAsync(query.Query, query.Top, query.Category, cancellationToken),
            _ => await SemanticSearchAsync(query.Query, query.Top, query.Category, cancellationToken)
        };
    }

    public async Task<SearchResponse> SemanticSearchAsync(string query, int top = 10, string? category = null, CancellationToken cancellationToken = default)
    {
        var stopwatch = Stopwatch.StartNew();

        if (_useMock)
        {
            return await MockSearchAsync(query, top, category, stopwatch);
        }

        var options = new SearchOptions
        {
            Size = top,
            QueryType = SearchQueryType.Semantic,
            SemanticSearch = new SemanticSearchOptions
            {
                SemanticConfigurationName = _config.SemanticConfigurationName,
                QueryCaption = new QueryCaption(QueryCaptionType.Extractive),
                QueryAnswer = new QueryAnswer(QueryAnswerType.Extractive)
            },
            Select = { "id", "title", "content", "summary", "category", "subCategory", "tags", "url", "lastUpdated" }
        };

        if (!string.IsNullOrEmpty(category))
        {
            options.Filter = $"category eq '{category}'";
        }

        return await ExecuteSearchAsync(query, options, stopwatch, cancellationToken);
    }

    public async Task<SearchResponse> KeywordSearchAsync(string query, int top = 10, string? category = null, CancellationToken cancellationToken = default)
    {
        var stopwatch = Stopwatch.StartNew();

        if (_useMock)
        {
            return await MockSearchAsync(query, top, category, stopwatch);
        }

        var options = new SearchOptions
        {
            Size = top,
            QueryType = SearchQueryType.Simple,
            Select = { "id", "title", "content", "summary", "category", "subCategory", "tags", "url", "lastUpdated" },
            HighlightFields = { "content", "title" }
        };

        if (!string.IsNullOrEmpty(category))
        {
            options.Filter = $"category eq '{category}'";
        }

        return await ExecuteSearchAsync(query, options, stopwatch, cancellationToken);
    }

    public async Task<SearchResponse> HybridSearchAsync(string query, int top = 10, string? category = null, CancellationToken cancellationToken = default)
    {
        var stopwatch = Stopwatch.StartNew();

        if (_useMock)
        {
            return await MockSearchAsync(query, top, category, stopwatch);
        }

        var options = new SearchOptions
        {
            Size = top,
            QueryType = SearchQueryType.Semantic,
            SemanticSearch = new SemanticSearchOptions
            {
                SemanticConfigurationName = _config.SemanticConfigurationName,
                QueryCaption = new QueryCaption(QueryCaptionType.Extractive)
            },
            Select = { "id", "title", "content", "summary", "category", "subCategory", "tags", "url", "lastUpdated" },
            HighlightFields = { "content", "title" }
        };

        if (!string.IsNullOrEmpty(category))
        {
            options.Filter = $"category eq '{category}'";
        }

        return await ExecuteSearchAsync(query, options, stopwatch, cancellationToken);
    }

    public async Task<Document?> GetDocumentByIdAsync(string documentId, CancellationToken cancellationToken = default)
    {
        if (_useMock)
        {
            await Task.Delay(10, cancellationToken);
            return MockDocuments.FirstOrDefault(d => d.Id == documentId);
        }

        try
        {
            var response = await _searchClient!.GetDocumentAsync<Document>(documentId, cancellationToken: cancellationToken);
            return response.Value;
        }
        catch (RequestFailedException ex) when (ex.Status == 404)
        {
            return null;
        }
    }

    public async Task<List<Document>> GetRecentDocumentsAsync(int days = 30, int top = 10, CancellationToken cancellationToken = default)
    {
        var cutoffDate = DateTimeOffset.UtcNow.AddDays(-days);
        if (_useMock)
        {
            await Task.Delay(10, cancellationToken);
            return MockDocuments
                .Where(d => d.LastUpdated.HasValue && d.LastUpdated.Value >= cutoffDate)
                .OrderByDescending(d => d.LastUpdated)
                .Take(top)
                .ToList();
        }

        var options = new SearchOptions
        {
            Size = top,
            Filter = $"lastUpdated ge {cutoffDate:O}",
            OrderBy = { "lastUpdated desc" },
            Select = { "id", "title", "summary", "category", "url", "lastUpdated" }
        };

        var results = await _searchClient!.SearchAsync<Document>("*", options, cancellationToken);
        var documents = new List<Document>();

        await foreach (var result in results.Value.GetResultsAsync())
        {
            documents.Add(result.Document);
        }

        return documents;
    }

    public async Task<List<ServiceCategory>> GetCategoriesAsync(CancellationToken cancellationToken = default)
    {
        if (_useMock)
        {
            await Task.Delay(10, cancellationToken);
            return MockDocuments
                .GroupBy(d => d.Category)
                .Select(g => new ServiceCategory
                {
                    Name = g.Key.ToLowerInvariant().Replace(" ", "-"),
                    DisplayName = g.Key,
                    DocumentCount = g.Count(),
                    Icon = GetCategoryIcon(g.Key),
                    SubCategories = g.Where(d => d.SubCategory != null).Select(d => d.SubCategory!).Distinct().ToList()
                })
                .OrderBy(c => c.DisplayName)
                .ToList();
        }

        var options = new SearchOptions
        {
            Size = 0,
            Facets = { "category,count:100" }
        };

        var results = await _searchClient!.SearchAsync<Document>("*", options, cancellationToken);
        var categories = new List<ServiceCategory>();

        if (results.Value.Facets.TryGetValue("category", out var facets))
        {
            foreach (var facet in facets)
            {
                var name = facet.Value?.ToString() ?? "";
                categories.Add(new ServiceCategory
                {
                    Name = name.ToLowerInvariant().Replace(" ", "-"),
                    DisplayName = name,
                    DocumentCount = (int)(facet.Count ?? 0),
                    Icon = GetCategoryIcon(name)
                });
            }
        }

        return categories.OrderBy(c => c.DisplayName).ToList();
    }

    public async Task<CategoryDetail?> GetCategoryByNameAsync(string categoryName, CancellationToken cancellationToken = default)
    {
        if (_useMock)
        {
            await Task.Delay(10, cancellationToken);
            var docs = MockDocuments.Where(d =>
                d.Category.Equals(categoryName, StringComparison.OrdinalIgnoreCase) ||
                d.Category.ToLowerInvariant().Replace(" ", "-") == categoryName.ToLowerInvariant()
            ).ToList();

            if (docs.Count == 0) return null;

            return new CategoryDetail
            {
                Name = categoryName.ToLowerInvariant().Replace(" ", "-"),
                DisplayName = docs.First().Category,
                DocumentCount = docs.Count,
                Icon = GetCategoryIcon(docs.First().Category),
                Documents = docs,
                SubCategories = docs.Where(d => d.SubCategory != null).Select(d => d.SubCategory!).Distinct().ToList()
            };
        }

        var options = new SearchOptions
        {
            Size = 50,
            Filter = $"category eq '{categoryName}'",
            Select = { "id", "title", "summary", "category", "subCategory", "url", "lastUpdated" }
        };

        var results = await _searchClient!.SearchAsync<Document>("*", options, cancellationToken);
        var documents = new List<Document>();

        await foreach (var result in results.Value.GetResultsAsync())
        {
            documents.Add(result.Document);
        }

        if (documents.Count == 0) return null;

        return new CategoryDetail
        {
            Name = categoryName.ToLowerInvariant().Replace(" ", "-"),
            DisplayName = documents.First().Category,
            DocumentCount = documents.Count,
            Icon = GetCategoryIcon(documents.First().Category),
            Documents = documents,
            SubCategories = documents.Where(d => d.SubCategory != null).Select(d => d.SubCategory!).Distinct().ToList()
        };
    }

    private async Task<SearchResponse> ExecuteSearchAsync(string query, SearchOptions options, Stopwatch stopwatch, CancellationToken cancellationToken)
    {
        try
        {
            var searchResults = await _searchClient!.SearchAsync<Document>(query, options, cancellationToken);
            var results = new List<SearchResult>();

            await foreach (var result in searchResults.Value.GetResultsAsync())
            {
                var searchResult = new SearchResult
                {
                    Document = result.Document,
                    Score = result.Score ?? 0
                };

                if (result.Highlights != null && result.Highlights.Count > 0)
                {
                    searchResult.Highlights = result.Highlights.ToDictionary(
                        h => h.Key,
                        h => h.Value.ToList()
                    );
                }

                if (result.SemanticSearch?.Captions != null)
                {
                    searchResult.Captions = result.SemanticSearch.Captions
                        .Select(c => c.Text)
                        .Where(t => !string.IsNullOrEmpty(t))
                        .ToList()!;
                }

                results.Add(searchResult);
            }

            stopwatch.Stop();

            return new SearchResponse
            {
                Query = query,
                Results = results,
                TotalCount = searchResults.Value.TotalCount ?? results.Count,
                SearchTimeMs = (int)stopwatch.ElapsedMilliseconds
            };
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Search failed for query: {Query}", query);
            throw;
        }
    }

    private async Task<SearchResponse> MockSearchAsync(string query, int top, string? category, Stopwatch stopwatch)
    {
        await Task.Delay(50); // Simulate network latency

        var queryLower = query.ToLowerInvariant();
        var results = MockDocuments
            .Where(d => category == null ||
                d.Category.Equals(category, StringComparison.OrdinalIgnoreCase) ||
                d.Category.ToLowerInvariant().Replace(" ", "-") == category.ToLowerInvariant())
            .Select(d => new
            {
                Document = d,
                Score = CalculateMockScore(d, queryLower)
            })
            .Where(r => r.Score > 0)
            .OrderByDescending(r => r.Score)
            .Take(top)
            .Select(r => new SearchResult
            {
                Document = r.Document,
                Score = r.Score,
                Captions = [GetMockCaption(r.Document, queryLower)]
            })
            .ToList();

        stopwatch.Stop();

        return new SearchResponse
        {
            Query = query,
            Results = results,
            TotalCount = results.Count,
            SearchTimeMs = (int)stopwatch.ElapsedMilliseconds,
            Facets = new Dictionary<string, List<FacetValue>>
            {
                ["category"] = MockDocuments
                    .GroupBy(d => d.Category)
                    .Select(g => new FacetValue { Value = g.Key, Count = g.Count() })
                    .ToList()
            }
        };
    }

    private static double CalculateMockScore(Document doc, string query)
    {
        var terms = query.Split(' ', StringSplitOptions.RemoveEmptyEntries);
        double score = 0;

        foreach (var term in terms)
        {
            if (doc.Title.Contains(term, StringComparison.OrdinalIgnoreCase))
                score += 2.0;
            if (doc.Content.Contains(term, StringComparison.OrdinalIgnoreCase))
                score += 1.0;
            if (doc.Tags.Any(t => t.Contains(term, StringComparison.OrdinalIgnoreCase)))
                score += 1.5;
            if (doc.Category.Contains(term, StringComparison.OrdinalIgnoreCase))
                score += 0.5;
        }

        return score;
    }

    private static string GetMockCaption(Document doc, string query)
    {
        var content = doc.Content;
        var terms = query.Split(' ', StringSplitOptions.RemoveEmptyEntries);

        foreach (var term in terms)
        {
            var index = content.IndexOf(term, StringComparison.OrdinalIgnoreCase);
            if (index >= 0)
            {
                var start = Math.Max(0, index - 50);
                var end = Math.Min(content.Length, index + term.Length + 100);
                return "..." + content[start..end] + "...";
            }
        }

        return content.Length > 150 ? content[..150] + "..." : content;
    }

    private static string GetCategoryIcon(string category)
    {
        return category.ToLowerInvariant() switch
        {
            "transportation" => "fa-bus",
            "business" => "fa-briefcase",
            "housing" => "fa-home",
            "education" => "fa-graduation-cap",
            "health" => "fa-heartbeat",
            "finance" => "fa-dollar-sign",
            _ => "fa-file-alt"
        };
    }
}
