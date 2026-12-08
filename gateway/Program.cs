var builder = WebApplication.CreateBuilder(args);

// YARP читает маршруты и кластеры из appsettings.json (секция ReverseProxy).
builder.Services.AddReverseProxy()
    .LoadFromConfig(builder.Configuration.GetSection("ReverseProxy"));

var app = builder.Build();

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "gateway" }));

app.MapGet("/", () => Results.Ok(new
{
    service = "warehouse-inventory API gateway",
    routes = new[] { "/api/items", "/api/items/{sku}", "/api/reports/low-stock" }
}));

app.MapReverseProxy();

app.Run();
