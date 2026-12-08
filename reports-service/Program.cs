using System.Net.Http.Json;

var builder = WebApplication.CreateBuilder(args);

// Адрес inventory-service задаётся через переменную окружения INVENTORY_URL
// (в docker-compose это http://inventory-service:8080).
var inventoryUrl = builder.Configuration["INVENTORY_URL"] ?? "http://inventory-service:8080";
builder.Services.AddHttpClient("inventory", client => client.BaseAddress = new Uri(inventoryUrl));

var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "reports-service" }));

// Отчёт по товарам с остатком ниже минимального порога.
// Сервис не ходит в БД напрямую — он запрашивает данные у inventory-service по HTTP.
app.MapGet("/api/reports/low-stock", async (IHttpClientFactory httpClientFactory) =>
{
    var client = httpClientFactory.CreateClient("inventory");
    List<ItemDto> items;
    try
    {
        items = await client.GetFromJsonAsync<List<ItemDto>>("/api/items") ?? new List<ItemDto>();
    }
    catch (HttpRequestException ex)
    {
        return Results.Problem(
            statusCode: StatusCodes.Status502BadGateway,
            title: "inventory-service недоступен",
            detail: ex.Message);
    }

    var lowStock = items.Where(i => i.Quantity < i.MinQuantity).OrderBy(i => i.Sku).ToList();
    return Results.Ok(new
    {
        generatedAt = DateTime.UtcNow,
        source = inventoryUrl,
        lowStockCount = lowStock.Count,
        items = lowStock
    });
});

app.Run();

// DTO товара, как его отдаёт inventory-service (camelCase, регистр не важен).
record ItemDto(string Sku, string Name, string Category, int Quantity, int MinQuantity);
