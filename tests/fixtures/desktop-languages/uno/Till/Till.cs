using Microsoft.UI.Xaml;
using Microsoft.UI.Xaml.Controls;

namespace Shop;

public partial class Till : Application
{
    Window? window;

    protected override void OnLaunched(LaunchActivatedEventArgs args)
    {
        window = new Window { Title = "Till", Content = new Button { Content = "Pay" } };
        window.Activate();
    }
}
