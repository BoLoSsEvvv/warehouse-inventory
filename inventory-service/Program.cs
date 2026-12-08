using InventoryService;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<InventoryDb>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("Default")));

var app = builder.Build();

// Инициализация БД с ретраями: PostgreSQL в контейнере может стартовать позже.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<InventoryDb>();
    for (var attempt = 1; ; attempt++)
    {
        try
        {
            db.Database.EnsureCreated();
            if (!db.Items.Any())
            {
                // Начальное наполнение для демонстрации.
                db.Items.AddRange(
                    new Item { Sku = "A1", Name = "Болты М6", Category = "Крепёж", Quantity = 120, MinQuantity = 20 },
                    new Item { Sku = "B2", Name = "Гайки М6", Category = "Крепёж", Quantity = 5, MinQuantity = 30 });
                db.SaveChanges();
            }
            app.Logger.LogInformation("PostgreSQL готова, таблица Items инициализирована");
            break;
        }
        catch (Exception ex) when (attempt < 30)
        {
            app.Logger.LogWarning("БД недоступна (попытка {Attempt}): {Message}. Повтор через 2 с", attempt, ex.Message);
            Thread.Sleep(2000);
        }
    }
}

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "inventory-service" }));

app.MapGet("/api/items", GetAllItems);
app.MapGet("/api/items/{sku}", GetItem);
app.MapPost("/api/items", CreateItem);
app.MapPut("/api/items/{sku}", UpdateItem);
app.MapDelete("/api/items/{sku}", DeleteItem);

app.Run();

static IResult GetAllItems(InventoryDb db) =>
    Results.Ok(db.Items.OrderBy(i => i.Sku).ToList());

static IResult GetItem(string sku, InventoryDb db) =>
    db.Items.Find(sku) is { } item
        ? Results.Ok(item)
        : Results.NotFound(new { error = $"Товар {sku} не найден" });

static IResult CreateItem(Item item, InventoryDb db)
{
    if (string.IsNullOrWhiteSpace(item.Sku))
        return Results.BadRequest(new { error = "Поле sku обязательно" });
    if (db.Items.Find(item.Sku) is not null)
        return Results.Conflict(new { error = $"Товар {item.Sku} уже существует" });

    db.Items.Add(item);
    db.SaveChanges();
    return Results.Created($"/api/items/{item.Sku}", item);
}

static IResult UpdateItem(string sku, Item update, InventoryDb db)
{
    var item = db.Items.Find(sku);
    if (item is null)
        return Results.NotFound(new { error = $"Товар {sku} не найден" });

    item.Name = update.Name;
    item.Category = update.Category;
    item.Quantity = update.Quantity;
    item.MinQuantity = update.MinQuantity;
    db.SaveChanges();
    return Results.Ok(item);
}

static IResult DeleteItem(string sku, InventoryDb db)
{
    var item = db.Items.Find(sku);
    if (item is null)
        return Results.NotFound(new { error = $"Товар {sku} не найден" });

    db.Items.Remove(item);
    db.SaveChanges();
    return Results.NoContent();
}
