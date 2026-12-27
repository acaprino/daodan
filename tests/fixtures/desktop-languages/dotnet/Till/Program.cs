using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Themes.Simple;

class Till : Application
{
    public override void OnFrameworkInitializationCompleted()
    {
        Styles.Add(new SimpleTheme());
        if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime desktop)
            desktop.MainWindow = new Window { Title = "Till", Width = 300, Height = 200, Content = new Button { Content = "Pay" } };
        base.OnFrameworkInitializationCompleted();
    }

    static int Main(string[] args) =>
        AppBuilder.Configure<Till>().UsePlatformDetect().StartWithClassicDesktopLifetime(args);
}
