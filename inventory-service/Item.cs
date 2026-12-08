namespace InventoryService;

/// <summary>
/// Товар на складе.
/// </summary>
public class Item
{
    /// <summary>Артикул (SKU) — первичный ключ.</summary>
    public string Sku { get; set; } = "";

    /// <summary>Название товара.</summary>
    public string Name { get; set; } = "";

    /// <summary>Категория (например, «Крепёж»).</summary>
    public string Category { get; set; } = "";

    /// <summary>Текущий остаток на складе.</summary>
    public int Quantity { get; set; }

    /// <summary>Минимальный порог остатка (ниже него товар попадает в отчёт).</summary>
    public int MinQuantity { get; set; }
}
