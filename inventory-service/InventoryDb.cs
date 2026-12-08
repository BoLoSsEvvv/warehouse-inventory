using Microsoft.EntityFrameworkCore;

namespace InventoryService;

/// <summary>
/// Контекст EF Core для PostgreSQL.
/// </summary>
public class InventoryDb : DbContext
{
    public InventoryDb(DbContextOptions<InventoryDb> options) : base(options)
    {
    }

    public DbSet<Item> Items => Set<Item>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Item>().HasKey(i => i.Sku);
        modelBuilder.Entity<Item>().Property(i => i.Sku).HasMaxLength(32);
        modelBuilder.Entity<Item>().Property(i => i.Name).HasMaxLength(200);
        modelBuilder.Entity<Item>().Property(i => i.Category).HasMaxLength(100);
    }
}
