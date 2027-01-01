using Uno.UI.Hosting;

namespace Shop;

static class Program
{
    static void Main() => UnoPlatformHostBuilder.Create().App(() => new Till()).UseX11().Build().Run();
}
