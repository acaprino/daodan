# mRemoteNG (`mremoteng`)

Written by `python tests/references/case_pages.py` from the references in `examples/mremoteng/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mRemoteNG/mRemoteNG |
| commit | 647e51342c41d7c8f609f5fef50ef5238ab1e9ff |
| licence | GPL-2.0-only |
| why | Windows Forms and .NET 11 multi-protocol remote connections manager split over two solutions under central package management (the app with its connectors, vendored ObjectListView, NUnit tests and a WiX installer; and a separate plugin solution whose assemblies the app loads by reflection), proving a large native desktop GUI with a COM ActiveX RDP reference, bundled PuTTY binary, file, SQL Server/MySQL and SQLite stores, password-vault integrations, no declared test or start command and a CI that only builds and releases. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 58 |
| flows | 13 |
| flow steps | 80 |
| modules | 14 |
| entry points | 60 |
| routes joined to callers | 0 |
| external calls | 26 |
| stores | 15 |
| declared commands | 24 |
| proposed commands | 2 |
| environment variables | 14 |
| of which secret | 6 |
| logins | 5 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mRemoteNG | altro | internal |  |  | Multi-protocol Windows desktop remote connections manager with external credential/cloud connectors, reflection-loaded plugins, and a WiX MSI installer. | mRemoteNG.sln, mRemoteNG.Plugins.sln, Directory.Packages.props | `[{"at": "mRemoteNG/mRemoteNG.csproj:18", "has": "<Description>Multi-protocol remote connections manager</Description>"}]` |  |  |  |  |  |
| mRemoteNG Desktop App | applicazione | internal | mRemoteNG | Windows PC | Main .NET 11 Windows Forms and WPF desktop application hosting docked connection panels, protocol engines, configuration stores, and the plugin host. | mRemoteNG/App, mRemoteNG/UI, mRemoteNG/Connection, mRemoteNG/Config, mRemoteNG/Tree, mRemoteNG/Container, mRemoteNG/Security, mRemoteNG/Credential, mRemoteNG/Messages, mRemoteNG/Themes, mRemoteNG/Tools, mRemoteNG/Plugins, mRemoteNG/Properties, mRemoteNG/Language, mRemoteNG/Schemas, mRemoteNG/mRemoteNG.csproj, mRemoteNG/App.config, mRemoteNG/log4net.config | `[{"at": "mRemoteNG/App/ProgramRoot.cs:38", "has": "public static void Main(string[] args)"}, {"at": "mRemoteNG/mRemoteNG.csproj:10", "has": "<OutputType>WinExe</OutputType>"}]` |  |  |  |  |  |
| External Connectors | altro | internal | mRemoteNG | Windows PC | Shared .NET library implementing integrations and modal credential dialogs for Delinea Secret Server, Passwordstate, 1Password CLI, HashiCorp Vault/OpenBao, and AWS EC2. | ExternalConnectors | `[{"at": "ExternalConnectors/ExternalConnectors.csproj:6", "has": "<OutputType>Library</OutputType>"}, {"at": "ExternalConnectors/DSS/SecretServerInterface.cs:12", "has": "public class SecretServerInterface"}]` |  |  |  |  |  |
| Plugin Contracts | altro | internal | mRemoteNG |  | Shared contract assembly (mRp.Contracts.dll) defining plugin lifecycle, tool window, context action, connection property, and address resolver interfaces. | mRemoteNG.PluginContracts | `[{"at": "mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj:11", "has": "<AssemblyName>mRp.Contracts</AssemblyName>"}, {"at": "mRemoteNG.PluginContracts/IPlugin.cs:1", "has": "namespace mRemoteNG.PluginContracts"}]` |  |  |  |  |  |
| Plugins | altro | internal | mRemoteNG |  | Separately built plugin assemblies (mRp.*.dll) discovered and loaded via AssemblyLoadContext reflection from the Plugins directory at startup. | mRemoteNG.Plugins.PortScan, mRemoteNG.Plugins.AWS, mRemoteNG.Plugins.SshTransfer, mRemoteNG.Plugins.MultiAddress | `[{"at": "mRemoteNG.Plugins.sln:8", "has": "mRemoteNG.Plugins.PortScan"}, {"at": "mRemoteNG/Plugins/PluginService.cs:152", "has": "AssemblyLoadContext.Default.LoadFromAssemblyPath(pluginPath)"}]` |  |  |  |  |  |
| Windows Installer | altro | internal | mRemoteNG | Windows PC | WiX Toolset v7 MSI package and .NET Framework 4.8.1 DTF custom actions checking Windows/RDP prerequisites, removing legacy NSIS installs, and deploying mRemoteNG. | mRemoteNGInstaller/Installer, mRemoteNGInstaller/CustomActions | `[{"at": "mRemoteNGInstaller/Installer/Installer.wixproj:1", "has": "<Project Sdk=\"WixToolset.Sdk/7.0.0\">"}, {"at": "mRemoteNGInstaller/Installer/mRemoteNG.wxs:3", "has": "<Package Name=\"$(var.ProductNameWithPlatform)\""}]` |  |  |  |  |  |
| SQL Connections Database | database | internal | mRemoteNG | Microsoft SQL Server, MySQL | Shared multi-user relational schema (tblCons, tblRoot, tblUpdate) storing encrypted connection trees and update timestamps in Microsoft SQL Server or MySQL. | mRemoteNG/Config/DataProviders/SqlDataProvider.cs, mRemoteNG/Config/DatabaseConnectors, mRemoteNG/Config/Serializers/ConnectionSerializers/Sql, mRemoteNG/Config/Serializers/Versioning | `[{"at": "mRemoteNG/Config/DataProviders/SqlDataProvider.cs:19", "has": "SELECT * FROM tblCons ORDER BY PositionID ASC"}, {"at": "mRemoteNG/Config/Connections/SqlConnectionsSaver.cs:185", "has": "INSERT INTO tblUpdate (LastUpdate) VALUES(@LastUpdate)"}]` |  |  |  |  |  |
| Local SQLite Stores | database | internal | mRemoteNG | Windows PC | Local SQLite databases on disk storing user profiles and RBAC permissions (mremoteng.profiles.db), encrypted connection profiles (connections.profile.db), and encrypted settings (mremoteng.settings.db). | mRemoteNG/Config/UserProfiles, mRemoteNG/Config/Settings/Store | `[{"at": "mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:18", "has": "public const string DatabaseFileName = \"mremoteng.profiles.db\";"}, {"at": "mRemoteNG/Config/Settings/Store/SettingsStoreInitializer.cs:22", "has": "public const string SettingsDatabaseFileName = \"mremoteng.settings.db\";"}]` |  |  |  |  |  |
| Main Workspace | schermata | internal | mRemoteNG Desktop App | Windows PC | Top-level WinForms DockPanel workspace (FrmMain), WPF startup splash screen, menus, quick-connect and external-tools toolbars, and About/UnhandledException dialogs. | mRemoteNG/UI/Forms/frmMain.cs, mRemoteNG/UI/Forms/FrmSplashScreenNew.xaml, mRemoteNG/UI/Forms/FrmSplashScreenNew.xaml.cs, mRemoteNG/UI/Menu, mRemoteNG/UI/Panels, mRemoteNG/UI/Controls/QuickConnectToolStrip.cs, mRemoteNG/UI/Controls/ExternalToolsToolStrip.cs, mRemoteNG/UI/Controls/MultiSshToolStrip.cs, mRemoteNG/UI/Forms/FrmAbout.cs, mRemoteNG/UI/Forms/FrmUnhandledException.cs, mRemoteNG/UI/Forms/frmChoosePanel.cs | `[{"at": "mRemoteNG/App/ProgramRoot.cs:275", "has": "Application.Run(FrmMain.Default);"}, {"at": "mRemoteNG/UI/Forms/frmMain.cs:47", "has": "public partial class FrmMain"}]` |  |  |  |  |  |
| Connection Tree Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked tree navigation panel listing connection folders, remote hosts, and imported PuTTY sessions with search, drag-and-drop, and context menus. | mRemoteNG/UI/Window/ConnectionTreeWindow.cs, mRemoteNG/UI/Controls/ConnectionTree, mRemoteNG/UI/Controls/ConnectionContextMenu.cs, mRemoteNG/Tree | `[{"at": "mRemoteNG/UI/Window/ConnectionTreeWindow.cs:28", "has": "public partial class ConnectionTreeWindow"}, {"at": "mRemoteNG/Tree/ClickHandlers/OpenConnectionClickHandler.cs:25", "has": "_connectionInitiator.OpenConnection(clickedNode);"}]` |  |  |  |  |  |
| Connection Sessions Panel | schermata | internal | mRemoteNG Desktop App | Windows PC | Tabbed MDI document panel hosting active remote protocol sessions (RDP ActiveX, embedded PuTTYNG/terminal, VNC, WebView2 HTTP/HTTPS, PowerShell, AnyDesk, integrated apps). | mRemoteNG/UI/Window/ConnectionWindow.cs, mRemoteNG/UI/Tabs, mRemoteNG/Connection/InterfaceControl.cs | `[{"at": "mRemoteNG/UI/Window/ConnectionWindow.cs:31", "has": "public partial class ConnectionWindow : BaseWindow"}, {"at": "mRemoteNG/Connection/ConnectionInitiator.cs:374", "has": "Control connectionContainer = connectionForm.AddConnectionTab("}]` |  |  |  |  |  |
| Connection Config Panel | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked property grid panel for viewing and editing connection properties, inheritance flags, external credential provider bindings, and plugin-defined properties. | mRemoteNG/UI/Window/ConfigWindow.cs, mRemoteNG/UI/Controls/ConnectionInfoPropertyGrid | `[{"at": "mRemoteNG/UI/Window/ConfigWindow.cs:24", "has": "public class ConfigWindow : BaseWindow"}, {"at": "mRemoteNG/UI/Window/ConfigWindow.cs:576", "has": "Runtime.ConnectionsService.SaveConnectionsAsync();"}]` |  |  |  |  |  |
| Options Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Multi-page application preferences window covering startup, appearance, themes, tabs/panels, connections, SQL database, credentials, security, backups, updates, notifications, and plugins. | mRemoteNG/UI/Window/OptionsWindow.cs, mRemoteNG/UI/Forms/frmOptions.cs, mRemoteNG/UI/Forms/OptionsPages | `[{"at": "mRemoteNG/UI/Window/OptionsWindow.cs:13", "has": "public partial class OptionsWindow : BaseWindow"}, {"at": "mRemoteNG/UI/Forms/frmOptions.cs:19", "has": "public partial class FrmOptions : Form"}]` |  |  |  |  |  |
| Active Directory Import Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked window browsing Active Directory organizational units over LDAP and importing computer accounts as RDP connections. | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs, mRemoteNG/UI/Controls/mrngAdTree.cs, mRemoteNG/Tools/ADhelper.cs | `[{"at": "mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs:14", "has": "public partial class ActiveDirectoryImportWindow : BaseWindow"}, {"at": "mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs:54", "has": "Import.ImportFromActiveDirectory("}]` |  |  |  |  |  |
| External Tools Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked window for creating, editing, saving, and launching external desktop tools with connection-variable argument expansion. | mRemoteNG/UI/Window/ExternalToolsWindow.cs | `[{"at": "mRemoteNG/UI/Window/ExternalToolsWindow.cs:18", "has": "public partial class ExternalToolsWindow"}]` |  |  |  |  |  |
| Update Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked update-check window displaying available release versions, changelogs, and triggering installer/portable downloads. | mRemoteNG/UI/Window/UpdateWindow.cs | `[{"at": "mRemoteNG/UI/Window/UpdateWindow.cs:20", "has": "public partial class UpdateWindow : BaseWindow"}, {"at": "mRemoteNG/UI/Window/UpdateWindow.cs:147", "has": "await _appUpdate.GetUpdateInfoAsync();"}]` |  |  |  |  |  |
| Notifications and Error Window | schermata | internal | mRemoteNG Desktop App | Windows PC | Docked notifications panel and message-collector pipeline routing information, warning, and error messages to the UI list, popups, and log writers. | mRemoteNG/UI/Window/ErrorAndInfoWindow.cs, mRemoteNG/Messages | `[{"at": "mRemoteNG/UI/Window/ErrorAndInfoWindow.cs:19", "has": "public partial class ErrorAndInfoWindow : BaseWindow"}, {"at": "mRemoteNG/Messages/MessageWriters/TextLogMessageWriter.cs:12", "has": "public void Write(IMessage message)"}]` |  |  |  |  |  |
| Export and Password Dialogs | schermata | internal | mRemoteNG Desktop App | Windows PC | Modal WinForms dialogs for exporting connection trees, prompting for file/profile encryption passwords, and selecting a user connection profile. | mRemoteNG/UI/Forms/FrmExport.cs, mRemoteNG/UI/Forms/FrmPassword.cs, mRemoteNG/UI/Forms/ProfileSelectionDialog.cs, mRemoteNG/UI/Forms/FrmInputBox.cs | `[{"at": "mRemoteNG/UI/Forms/FrmExport.cs:16", "has": "public partial class FrmExport"}, {"at": "mRemoteNG/UI/Forms/FrmPassword.cs:16", "has": "public partial class FrmPassword : IKeyProvider"}, {"at": "mRemoteNG/UI/Forms/ProfileSelectionDialog.cs:9", "has": "internal sealed class ProfileSelectionDialog : Form"}]` |  |  |  |  |  |
| Connection Engine and Protocols | altro | internal | mRemoteNG Desktop App |  | Session initiator, SSH tunnel orchestrator, and protocol implementations for RDP (MSTSCLib ActiveX), VNC, ARD, SSH/Telnet/rlogin/RAW (PuTTYNG/Windows Terminal), HTTP/HTTPS (WebView2), PowerShell, WSL, AnyDesk, integrated apps, and Wake-on-LAN. | mRemoteNG/Connection/ConnectionInitiator.cs, mRemoteNG/Connection/Protocol, mRemoteNG/Tools/ProcessController.cs, mRemoteNG/Tools/PuttyProcessController.cs, mRemoteNG/Tools/WakeOnLan.cs | `[{"at": "mRemoteNG/Connection/ConnectionInitiator.cs:73", "has": "public async void OpenConnection("}, {"at": "mRemoteNG/Connection/Protocol/ProtocolFactory.cs:24", "has": "public ProtocolBase CreateProtocol(ConnectionInfo connectionInfo)"}]` |  |  |  |  |  |
| Connections and Persistence Service | altro | internal | mRemoteNG Desktop App |  | Central service loading, saving, encrypting, importing, and exporting connection trees across XML files, SQL databases, encrypted SQLite profiles, CSV, RDP/RDG/RoyalTS/SecureCRT files, and Active Directory. | mRemoteNG/Connection/ConnectionsService.cs, mRemoteNG/Config/Connections, mRemoteNG/Config/Import, mRemoteNG/Config/Serializers, mRemoteNG/App/Import.cs, mRemoteNG/App/Export.cs, mRemoteNG/App/Initialization/CredsAndConsSetup.cs, mRemoteNG/Security | `[{"at": "mRemoteNG/Connection/ConnectionsService.cs:131", "has": "public void LoadConnections(bool useDatabase, bool import, string connectionFileName)"}, {"at": "mRemoteNG/Connection/ConnectionsService.cs:235", "has": "public void SaveConnections(ConnectionTreeModel connectionTreeModel"}]` |  |  |  |  |  |
| Plugin Host | altro | internal | mRemoteNG Desktop App |  | Reflection-based plugin loader, compatibility checker, address-resolution dispatcher, and tool-window host bridging mRemoteNG to mRp.*.dll plugins. | mRemoteNG/Plugins | `[{"at": "mRemoteNG/Plugins/PluginService.cs:133", "has": "public void LoadPlugins()"}, {"at": "mRemoteNG/Plugins/PluginService.cs:294", "has": "public async Task ResolveConnectionAddressAsync("}]` |  |  |  |  |  |
| External Tools Runner | altro | internal | mRemoteNG Desktop App |  | Service managing external application definitions, variable expansion, process launching, and XML persistence (extApps.xml). | mRemoteNG/Tools/ExternalTool.cs, mRemoteNG/Tools/ExternalToolsService.cs, mRemoteNG/Tools/ExternalToolArgumentParser.cs, mRemoteNG/Config/Settings/ExternalAppsLoader.cs, mRemoteNG/Config/Settings/ExternalAppsSaver.cs | `[{"at": "mRemoteNG/Tools/ExternalTool.cs:121", "has": "public void Start(ConnectionInfo startConnectionInfo"}, {"at": "mRemoteNG/Config/Settings/ExternalAppsLoader.cs:37", "has": "public void LoadExternalAppsFromXML()"}]` |  |  |  |  |  |
| App Updater | altro | internal | mRemoteNG Desktop App |  | Updater checking release channels on mremoteng.org, fetching changelogs, downloading updates, verifying Authenticode signatures and SHA-512 checksums, and launching the installer on shutdown. | mRemoteNG/App/Checks/AppUpdater.cs, mRemoteNG/App/Checks/UpdateInfo.cs, mRemoteNG/App/Checks/UpdateFile.cs, mRemoteNG/App/Info/UpdateChannelInfo.cs, mRemoteNG/Tools/Authenticode.cs, mRemoteNG/App/Shutdown.cs | `[{"at": "mRemoteNG/App/Checks/AppUpdater.cs:216", "has": "public async Task GetUpdateInfoAsync()"}, {"at": "mRemoteNG/App/Checks/AppUpdater.cs:100", "has": "public async Task DownloadUpdateAsync(IProgress<int> progress)"}]` |  |  |  |  |  |
| Settings and Logging | altro | internal | mRemoteNG Desktop App |  | Application settings loader/saver, Windows Registry GPO override loader, PuTTY registry session watcher, DockPanel layout persistence, theme manager, and log4net file/syslog logger. | mRemoteNG/Config/Settings, mRemoteNG/App/Logger.cs, mRemoteNG/Themes, mRemoteNG/Config/Putty, mRemoteNG/Tools/WindowsRegistry, mRemoteNG/Tools/IeBrowserEmulation.cs | `[{"at": "mRemoteNG/Config/Settings/SettingsLoader.cs:44", "has": "public void LoadSettings()"}, {"at": "mRemoteNG/App/Logger.cs:76", "has": "public void ConfigureSyslog()"}]` |  |  |  |  |  |
| SQL Connections Synchronizer | lavoro a orario | internal | mRemoteNG Desktop App |  | Periodic 3-second timer polling tblUpdate in the configured SQL database and reloading the connection tree when another user saves changes. | mRemoteNG/Config/Connections/Multiuser/RemoteConnectionsSyncronizer.cs, mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs | `[{"at": "mRemoteNG/Config/Connections/Multiuser/RemoteConnectionsSyncronizer.cs:24", "has": "_updateTimer = new System.Timers.Timer(3000);"}, {"at": "mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs:24", "has": "_dbQuery = _dbConnector.DbCommand(\"SELECT * FROM tblUpdate\");"}]` |  |  |  |  |  |
| Connections Auto-Save Timer | lavoro a orario | internal | mRemoteNG Desktop App |  | WinForms timer configured from AutoSaveEveryMinutes that periodically triggers asynchronous saving of the loaded connection tree. | mRemoteNG/UI/Forms/frmMain.cs::TmrAutoSave_Tick, mRemoteNG/Config/Settings/SettingsLoader.cs::SetAutoSave | `[{"at": "mRemoteNG/UI/Forms/frmMain.cs:651", "has": "private void TmrAutoSave_Tick(object sender, EventArgs e)"}, {"at": "mRemoteNG/Config/Settings/SettingsLoader.cs:120", "has": "MainForm.tmrAutoSave.Interval = Properties.OptionsConnectionsPage.Default.AutoSaveEveryMinutes * 60000;"}]` |  |  |  |  |  |
| Connections XML Store | filesystem | internal | mRemoteNG Desktop App | Windows PC | Local connection configuration XML file (confCons.xml) with rolling backups, atomic writes, and optional AES/Rijndael encryption. | mRemoteNG/App/Info/ConnectionsFileInfo.cs, mRemoteNG/Config/DataProviders/FileDataProvider.cs, mRemoteNG/Config/DataProviders/FileDataProviderWithRollingBackup.cs, mRemoteNG/Config/DataProviders/AtomicFile.cs, mRemoteNG/Schemas/mremoteng_confcons_v2_9.xsd | `[{"at": "mRemoteNG/App/Info/ConnectionsFileInfo.cs:10", "has": "public static readonly string DefaultConnectionsFile = \"confCons.xml\";"}, {"at": "mRemoteNG/Config/Connections/XmlConnectionsSaver.cs:51", "has": "FileDataProviderWithRollingBackup fileDataProvider = new(_connectionFileName);"}]` |  |  |  |  |  |
| App Config and Log Files | filesystem | internal | mRemoteNG Desktop App | Windows PC | Local application data files on disk storing DockPanel layout (pnlLayout.xml), external tools (extApps.xml), local SQL connection state (LocalConnectionProperties.xml), themes, credential repositories, and rolling log files (mRemoteNG.log). | mRemoteNG/App/Info/SettingsFileInfo.cs, mRemoteNG/App/Logger.cs, mRemoteNG/log4net.config, mRemoteNG/Config/Settings/DockPanelLayoutLoader.cs, mRemoteNG/Config/Settings/DockPanelLayoutSaver.cs | `[{"at": "mRemoteNG/App/Info/SettingsFileInfo.cs:18", "has": "public static string LayoutFileName { get; } = \"pnlLayout.xml\";"}, {"at": "mRemoteNG/App/Logger.cs:159", "has": "if (logFileName == null) return \"mRemoteNG.log\";"}]` |  |  |  |  |  |
| Plugins Directory | filesystem | internal | mRemoteNG Desktop App | Windows PC | Filesystem folder (<AppBase>/Plugins or user-configured paths) scanned at startup for reflection-loaded plugin assemblies (mRp.*.dll). | mRemoteNG/Plugins/PluginService.cs::GetDefaultPluginDirectory | `[{"at": "mRemoteNG/Plugins/PluginService.cs:72", "has": "return Path.Combine(AppContext.BaseDirectory, \"Plugins\");"}]` |  |  |  |  |  |
| Bundled PuTTYNG Binary | filesystem | internal | mRemoteNG Desktop App | Windows PC | Committed PuTTYNG.exe executable launched and embedded inside connection tabs for SSH, Telnet, rlogin, RAW, and SSH tunnel sessions. | mRemoteNG/PuTTYNG.exe, PuTTYNG.exe | `[{"at": "mRemoteNG/Connection/Protocol/PuttyBase.cs:621", "has": "PuttyProcess.Start();"}]` |  |  |  |  |  |
| Port Scan Plugin | schermata | internal | Plugins | Windows PC | Plugin (mRp.PortScan.dll) providing a docked Port Scan tool window that probes IP ranges for open protocol ports and imports discovered hosts into the connection tree. | mRemoteNG.Plugins.PortScan | `[{"at": "mRemoteNG.Plugins.PortScan/PortScanPlugin.cs:11", "has": "public string Id => \"mRp.PortScan\";"}, {"at": "mRemoteNG.Plugins.PortScan/PortScanControl.cs:348", "has": "_pluginContext.Connections.ImportConnections(requests);"}]` |  |  |  |  |  |
| SSH File Transfer Plugin | schermata | internal | Plugins | Windows PC | Plugin (mRp.SshTransfer.dll) providing a docked SSH File Transfer tool window that uploads local files to remote SSH hosts over SCP or SFTP using SSH.NET. | mRemoteNG.Plugins.SshTransfer | `[{"at": "mRemoteNG.Plugins.SshTransfer/SshTransferPlugin.cs:12", "has": "public string Id => \"mRp.SshTransfer\";"}, {"at": "mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs:45", "has": "ScpClient = new ScpClient(_host, _port, _user, _password);"}]` |  |  |  |  |  |
| AWS EC2 Plugin | altro | internal | Plugins |  | Plugin (mRp.AWS.dll) adding AWS EC2 instance ID and region properties to connections and dynamically resolving hostnames via ExternalConnectors.AWS before connecting. | mRemoteNG.Plugins.AWS | `[{"at": "mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs:15", "has": "public string Id => \"mRp.AWS\";"}, {"at": "mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs:75", "has": "EC2FetchDataService.GetEC2InstanceDataAsync"}]` |  |  |  |  |  |
| Multi-Address Plugin | altro | internal | Plugins |  | Plugin (mRp.MultiAddress.dll) allowing separate saved hostname and IP address fields with primary selection and DNS match verification before connecting. | mRemoteNG.Plugins.MultiAddress | `[{"at": "mRemoteNG.Plugins.MultiAddress/MultiAddressPlugin.cs:41", "has": "public string Id => \"mRp.MultiAddress\";"}, {"at": "mRemoteNG.Plugins.MultiAddress/MultiAddressPlugin.cs:27", "has": "Dns.GetHostAddressesAsync(hostname, cancellationToken)"}]` |  |  |  |  |  |
| Connection | entità | internal | mRemoteNG Desktop App | Connections XML Store, SQL Connections Database, Local SQLite Stores | Tree node representing a remote host connection or folder container with protocol, credentials, inheritance, and plugin properties. | mRemoteNG/Connection/ConnectionInfo.cs, mRemoteNG/Container/ContainerInfo.cs, mRemoteNG/Tree/ConnectionTreeModel.cs, store:sql/tblCons, store:xml/confCons.xml | `[{"at": "mRemoteNG/Connection/ConnectionInfo.cs:31", "has": "public class ConnectionInfo"}]` |  |  |  |  |  |
| User Profile | entità | internal | Local SQLite Stores | Local SQLite Stores | Local RBAC user account, PBKDF2 password hash, and per-profile access grant controlling encrypted SQLite connection profiles. | mRemoteNG/Config/UserProfiles/UserProfile.cs, mRemoteNG/Config/UserProfiles/ConnectionProfile.cs, store:sqlite-profiles/users, store:sqlite-profiles/profiles | `[{"at": "mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:110", "has": "public UserProfileSession Authenticate(string userName, SecureString password)"}]` |  |  |  |  |  |
| Credential Record | entità | internal | mRemoteNG Desktop App | App Config and Log Files | Reusable credential entry (username, domain, encrypted password) stored in XML credential repositories (currently behind a disabled feature flag). | mRemoteNG/Credential/CredentialRecord.cs, mRemoteNG/Credential/Repositories/XmlCredentialRepository.cs, mRemoteNG/Schemas/mremoteng_creds_v1_0.xsd | `[{"at": "mRemoteNG/Credential/Repositories/XmlCredentialRepository.cs:40", "has": "public void LoadCredentials(SecureString key)"}]` |  |  |  |  |  |
| External Tool Definition | entità | internal | mRemoteNG Desktop App | App Config and Log Files | Configured desktop tool entry (executable path, arguments, working directory, integration and elevation flags) stored in extApps.xml. | mRemoteNG/Tools/ExternalTool.cs, store:xml/extApps.xml | `[{"at": "mRemoteNG/Tools/ExternalTool.cs:20", "has": "public class ExternalTool : INotifyPropertyChanged"}]` |  |  |  |  |  |
| Desktop User | attore | external |  |  | IT administrator or engineer operating mRemoteNG on Windows to organize, connect to, and manage remote servers. |  | `[{"at": "mRemoteNG/UI/Forms/frmMain.cs:47", "has": "public partial class FrmMain"}]` | mRemoteNG/UI/Forms/frmMain.cs:47 |  |  |  |  |
| Release Maintainer | attore | external |  |  | Project maintainer triggering nightly build/release workflows on GitHub Actions and publishing release announcements. |  | `[{"at": ".github/workflows/Build_mR-NB.yml:7", "has": "workflow_dispatch:"}]` | .github/workflows/Build_mR-NB.yml:7, .github/workflows/post_2_Reddit.yml:4 |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows 10/11 desktop host providing .NET 11 Windows Desktop runtime, WinForms/WPF, MSTSCLib ActiveX, WebView2 runtime, DPAPI, and external process hosting. |  | `[{"at": "mRemoteNG/mRemoteNG.csproj:11", "has": "<TargetFramework>net11.0-windows10.0.26100.0</TargetFramework>"}]` | mRemoteNG/mRemoteNG.csproj:11, mRemoteNG/mRemoteNG.csproj:117 |  |  |  |  |
| Windows Registry | filesystem | external |  | Windows PC | Windows Registry hives read and written for policy overrides, PuTTY session definitions (with WMI change watching), IE emulation keys, installer paths, and external connector settings. |  | `[{"at": "mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs:19", "has": "private const string PuttySessionsKey = \"Software\\\\SimonTatham\\\\PuTTY\\\\Sessions\";"}]` | mRemoteNG/Config/Settings/Registry/RegistryLoader.cs:83, mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs:19, ExternalConnectors/DSS/SecretServerInterface.cs:33 |  |  |  |  |
| Remote Hosts | servizio o API | external |  |  | Target remote servers, desktops, network devices, and web interfaces managed via mRemoteNG protocol sessions, file transfers, and port scans. |  | `[{"at": "mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:232", "has": "_rdpClient.Connect();"}]` | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:232, mRemoteNG/Connection/Protocol/PuttyBase.cs:621, mRemoteNG/Connection/Protocol/VNC/Connection.Protocol.VNC.cs:66, mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs:46 | piattaforma di integrazione | target remote servers, desktops, network devices, and web panels managed through mRemoteNG | RDP, VNC, ARD, SSH, Telnet, rlogin, RAW, HTTP/HTTPS, PowerShell, AnyDesk, SCP/SFTP, Wake-on-LAN UDP, and TCP port probes |  |
| Microsoft SQL Server | database | external |  |  | External Microsoft SQL Server instance optionally hosting shared multi-user connection tables (tblCons, tblRoot, tblUpdate). |  | `[{"at": "mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:28", "has": "\"mssql\" => new MSSqlDatabaseConnector"}]` | mRemoteNG/Config/DatabaseConnectors/MSSqlDatabaseConnector.cs, mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:28 | provider | shared multi-user connections database engine | TDS queries and updates via Microsoft.Data.SqlClient | microsoft-sql-server |
| MySQL | database | external |  |  | External MySQL server instance optionally hosting shared multi-user connection tables (tblCons, tblRoot, tblUpdate). |  | `[{"at": "mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:26", "has": "\"mysql\" => new MySqlDatabaseConnector"}]` | mRemoteNG/Config/DatabaseConnectors/MySqlDatabaseConnector.cs, mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:26 | provider | shared multi-user connections database engine | TCP SQL queries and updates via MySql.Data | mysql |
| Active Directory | servizio o API | external |  |  | Enterprise Active Directory domain queried over LDAP/LDAPS to browse organizational units and import computer accounts as RDP connections. |  | `[{"at": "mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs:92", "has": "ldapSearcher.SearchRoot = new DirectoryEntry(ldapPath);"}]` | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs:92, mRemoteNG/Tools/ADhelper.cs:26 | piattaforma di integrazione | directory source of organizational units and Windows computer accounts | LDAP and LDAPS queries via System.DirectoryServices |  |
| Delinea Secret Server | servizio o API | external |  |  | External Delinea (Thycotic) Secret Server vault queried via REST API for RDP and SSH credentials and private keys. |  | `[{"at": "ExternalConnectors/DSS/SecretServerInterface.cs:153", "has": "SecretModel secret = client.GetSecretAsync(false, true, secretID, null).Result;"}]` | ExternalConnectors/DSS/SecretServerInterface.cs:153, ExternalConnectors/DSS/SecretServerInterface.cs:316 | piattaforma di integrazione | external credential and SSH private-key vault | HTTPS REST API with OAuth2 password grant or Windows Integrated Authentication |  |
| Passwordstate | servizio o API | external |  |  | External Click Studios Passwordstate server queried via REST API for RDP and SSH credentials and private keys. |  | `[{"at": "ExternalConnectors/CPS/PasswordstateInterface.cs:166", "has": "string url = $\"{CPSConnectionData.ssUrl}/api/passwords/{secretID}\";"}]` | ExternalConnectors/CPS/PasswordstateInterface.cs:150, ExternalConnectors/CPS/PasswordstateInterface.cs:166 | piattaforma di integrazione | external credential and SSH private-key vault | HTTPS REST API calls with APIKey/OTP headers or Windows Integrated Authentication |  |
| 1Password | servizio o API | external |  |  | External 1Password vault accessed through the local op.exe CLI to read session usernames, passwords, domains, and SSH keys. |  | `[{"at": "ExternalConnectors/OP/OnePasswordCli.cs:114", "has": "var exitCode = RunCommand(OnePasswordCliExecutable, args, out var output, out var error);"}]` | ExternalConnectors/OP/OnePasswordCli.cs:15, ExternalConnectors/OP/OnePasswordCli.cs:114 | piattaforma di integrazione | external credential and SSH key vault | local op.exe CLI process invocations returning JSON item fields | 1password |
| Vault / OpenBao | servizio o API | external |  |  | External HashiCorp Vault or OpenBao server queried via VaultSharp for KV v2 secrets, dynamic/static OpenLDAP credentials, and SSH OTPs. |  | `[{"at": "ExternalConnectors/VO/VaultOpenbao.cs:64", "has": "vaultClient.V1.Secrets.SSH.GetCredentialsAsync(role, address, username, mount)"}]` | ExternalConnectors/VO/VaultOpenbao.cs:29, ExternalConnectors/VO/VaultOpenbao.cs:64, ExternalConnectors/VO/VaultOpenbao.cs:73 | piattaforma di integrazione | external secrets manager supplying KV passwords, dynamic/static OpenLDAP credentials, and SSH OTPs | HTTPS REST API via VaultSharp with token authentication | hashicorp_vault |
| AWS Compute (EC2) | servizio o API | external |  |  | Amazon Web Services EC2 API queried by ExternalConnectors.AWS to resolve EC2 instance IDs to their public IP addresses before connecting. |  | `[{"at": "ExternalConnectors/AWS/EC2FetchDataService.cs:47", "has": "DescribeInstancesResponse response = await _client.DescribeInstancesAsync(request);"}]` | ExternalConnectors/AWS/EC2FetchDataService.cs:40, ExternalConnectors/AWS/EC2FetchDataService.cs:47 | piattaforma di integrazione | cloud compute API resolving EC2 instance IDs to public IP addresses | HTTPS DescribeInstances API calls via AWSSDK.EC2 | aws.ec2 |
| mRemoteNG Update Server | servizio o API | external |  |  | Project update endpoint at mremoteng.org serving release channel descriptors, changelogs, and installer/portable download packages. |  | `[{"at": "mRemoteNG/Properties/OptionsUpdatesPage.settings:12", "has": "https://mremoteng.org/"}]` | mRemoteNG/Properties/OptionsUpdatesPage.settings:12, mRemoteNG/App/Checks/AppUpdater.cs:228 | provider | release update channel metadata, changelog, and installer download host | HTTPS GET requests to mremoteng.org |  |
| Remote Syslog Server | servizio o API | external |  |  | Optional remote syslog collector receiving forwarded mRemoteNG log messages over UDP (RFC 3164). |  | `[{"at": "mRemoteNG/App/Logger.cs:139", "has": "var appender = new RemoteSyslogAppender"}]` | mRemoteNG/App/Logger.cs:103, mRemoteNG/App/Logger.cs:139 | provider | optional centralized log collector receiving forwarded application logs | UDP RFC 3164 messages via log4net RemoteSyslogAppender |  |
| GitHub | servizio o API | external |  |  | GitHub repository, GitHub Actions Windows build runners, and GitHub Releases hosting nightly ZIP archives and raw project documents. |  | `[{"at": ".github/workflows/Build_mR-NB.yml:396", "has": "uses: softprops/action-gh-release"}]` | .github/workflows/Build_mR-NB.yml:396, mRemoteNG/UI/Forms/FrmAbout.cs:78 | provider | source repository, Actions CI/CD runners, and release artifact hosting | GitHub Actions workflows and softprops/action-gh-release API calls | github |
| NuGet | servizio o API | external |  |  | NuGet package registry providing .NET runtime, UI, database, crypto, WiX, and test dependencies declared in Directory.Packages.props. |  | `[{"at": ".github/workflows/Build_mR-NB.yml:150", "has": "dotnet restore $projectPath"}]` | .github/workflows/Build_mR-NB.yml:148, Directory.Packages.props | provider | .NET package registry supplying build, runtime, WiX, and test dependencies | dotnet restore over HTTPS using Directory.Packages.props central versions | nuget |
| Reddit | servizio o API | external |  |  | Reddit API receiving automated community posts from the post_2_Reddit.yml GitHub Actions workflow. |  | `[{"at": ".github/workflows/post_2_Reddit.yml:47", "has": "https://oauth.reddit.com/api/submit"}]` | .github/workflows/post_2_Reddit.yml:31, .github/workflows/post_2_Reddit.yml:47 | piattaforma di integrazione | community forum receiving release announcements | OAuth2 token request and REST API submit calls from GitHub Actions | reddit |
| Read The Docs | servizio o API | external |  |  | Read the Docs service building and hosting Sphinx HTML and PDF documentation from mRemoteNGDocumentation/conf.py. |  | `[{"at": ".readthedocs.yaml:10", "has": "configuration: mRemoteNGDocumentation/conf.py"}]` | .readthedocs.yaml:9 | provider | hosted Sphinx documentation builder and publisher | repository build configuration via .readthedocs.yaml | readthedocs |
| Renovate | servizio o API | external |  |  | Renovate dependency automation app monitoring NuGet and GitHub Actions dependencies per renovate.json. |  | `[{"at": "renovate.json:1", "has": "{"}]` | renovate.json | provider | automated dependency update bot opening pull requests | GitHub App configured via renovate.json | renovate |

## 4. Flows

### Application startup, settings loading, and plugin discovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, operativo |
| nodes | Desktop User, Main Workspace, Settings and Logging, App Config and Log Files, Windows Registry, Plugin Host, Plugins Directory, Connections and Persistence Service, Connections XML Store, SQL Connections Synchronizer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Main Workspace | Desktop User launches mRemoteNG.exe, which initializes WinForms/WPF splash, loads settings and plugins, and opens the connection store. |

**Effects**

| node | what |
| --- | --- |
| Main Workspace | DockPanel workspace, menus, toolbars, and connection tree are displayed. |
| Plugin Host | Compatible plugin assemblies from Plugins Directory are initialized and registered. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Main Workspace | process launch and command-line flags | attiva | mRemoteNG/App/ProgramRoot.cs:275 | Application.Run(FrmMain.Default); |
| 2 | Main Workspace | Settings and Logging | startup settings and layout load request | chiama | mRemoteNG/UI/Forms/frmMain.cs:242 | settingsLoader.LoadSettings(); |
| 3 | App Config and Log Files | Settings and Logging | DockPanel layout XML and external tools XML | legge | mRemoteNG/UI/Forms/frmMain.cs:263 | uiLoader.LoadPanelsFromXml(); |
| 4 | Windows Registry | Settings and Logging | policy setting overrides and PuTTY session definitions | legge | mRemoteNG/App/Startup.cs:34 | _RegistryLoader = RegistryLoader.Instance; |
| 5 | Main Workspace | Plugin Host | plugin discovery trigger | chiama | mRemoteNG/UI/Forms/frmMain.cs:252 | Runtime.PluginService.LoadPlugins(); |
| 6 | Plugins Directory | Plugin Host | plugin DLL assemblies (mRp.*.dll) | legge | mRemoteNG/Plugins/PluginService.cs:152 | AssemblyLoadContext.Default.LoadFromAssemblyPath(pluginPath) |
| 7 | Main Workspace | Connections and Persistence Service | startup connections load request | chiama | mRemoteNG/UI/Forms/frmMain.cs:480 | new CredsAndConsSetup().LoadCredsAndCons(); |
| 8 | Connections XML Store | Connections and Persistence Service | connection tree XML document | legge | mRemoteNG/Config/Connections/XmlConnectionsLoader.cs:31 | string xmlString = dataProvider.Load(); |
| 9 | Main Workspace | SQL Connections Synchronizer | enable multi-user SQL polling when SQL backend is active | attiva | mRemoteNG/App/Startup.cs:77 | Runtime.ConnectionsService.RemoteConnectionsSyncronizer.Enable(); |

### Local user profile authentication and encrypted SQLite profile loading

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | Desktop User, Export and Password Dialogs, Connections and Persistence Service, Local SQLite Stores, User Profile |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Export and Password Dialogs | When user profiles are enabled, the user enters a profile password and chooses a connection profile at startup. |

**Effects**

| node | what |
| --- | --- |
| Connections and Persistence Service | Authenticated UserProfileSession unlocks and loads the selected encrypted SQLite connection profile. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Export and Password Dialogs | profile password and selected profile | attiva | mRemoteNG/App/Runtime.cs:87 | MiscTools.PasswordDialog("Profile password", true) |
| 2 | Export and Password Dialogs | Local SQLite Stores | username and password for PBKDF2 verification | chiama | mRemoteNG/App/Runtime.cs:108 | UserProfileStore.Authenticate(user.UserName, password) |
| 3 | User Profile | Local SQLite Stores | stored user hash and profile access grants | legge | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:113 | VerifyPassword(user.Id, password) |
| 4 | Export and Password Dialogs | Connections and Persistence Service | selected ConnectionProfile | chiama | mRemoteNG/App/Runtime.cs:118 | ProfileSelectionDialog.Select(profiles) |
| 5 | Local SQLite Stores | Connections and Persistence Service | decrypted connection tree payload from connections.profile.db | legge | mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs:73 | _cryptographyProvider.Decrypt(encryptedData, _encryptionKey) |

### Open remote connection with plugin address resolution and protocol session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop User, Connection Tree Window, Connection Engine and Protocols, Plugin Host, AWS EC2 Plugin, Multi-Address Plugin, External Connectors, AWS Compute (EC2), Connection Sessions Panel, Bundled PuTTYNG Binary, Remote Hosts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connection Tree Window | Desktop User double-clicks or chooses Connect on a host in the connection tree (or enters a target in Quick Connect). |

**Effects**

| node | what |
| --- | --- |
| Connection Sessions Panel | New ConnectionTab opens hosting the active remote session (RDP, VNC, SSH/Telnet via PuTTYNG, HTTP/HTTPS WebView2, PowerShell, WSL, or AnyDesk). |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Connection Tree Window | selected connection target | attiva | mRemoteNG/UI/Window/ConnectionTreeWindow.cs:394 | Runtime.ConnectionInitiator.OpenConnection(SelectedNode); |
| 2 | Connection Tree Window | Connection Engine and Protocols | ConnectionInfo open request | chiama | mRemoteNG/Tree/ClickHandlers/OpenConnectionClickHandler.cs:25 | _connectionInitiator.OpenConnection(clickedNode); |
| 3 | Connection Engine and Protocols | Plugin Host | pre-connect hostname resolution request | chiama | mRemoteNG/Connection/ConnectionInitiator.cs:87 | await Runtime.PluginService.ResolveConnectionAddressAsync(connectionInfo); |
| 4 | Plugin Host | AWS EC2 Plugin | EC2 instance ID and region properties | chiama | mRemoteNG/Plugins/PluginService.cs:304 | await plugin.ResolveAsync(connection, cancellationToken) |
| 5 | AWS EC2 Plugin | External Connectors | EC2 instance lookup request | chiama | mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs:75 | EC2FetchDataService.GetEC2InstanceDataAsync |
| 6 | External Connectors | AWS Compute (EC2) | DescribeInstances request | chiama | ExternalConnectors/AWS/EC2FetchDataService.cs:47 | await _client.DescribeInstancesAsync(request) |
| 7 | Plugin Host | Multi-Address Plugin | saved hostname and IP address selection/DNS check | chiama | mRemoteNG.Plugins.MultiAddress/MultiAddressPlugin.cs:155 | await ResolveHostAddressesAsync(hostname, cancellationToken) |
| 8 | Connection Engine and Protocols | Connection Sessions Panel | ConnectionTab container and InterfaceControl | chiama | mRemoteNG/Connection/ConnectionInitiator.cs:374 | connectionForm.AddConnectionTab( |
| 9 | Connection Engine and Protocols | Bundled PuTTYNG Binary | SSH/Telnet/rlogin/RAW process launch and window embedding | usa | mRemoteNG/Connection/Protocol/PuttyBase.cs:621 | PuttyProcess.Start(); |
| 10 | Connection Engine and Protocols | Remote Hosts | remote desktop, terminal, VNC, web, or PowerShell session traffic | chiama | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:232 | _rdpClient.Connect(); |

### Fetch remote session credentials from external password vaults

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Connection Engine and Protocols, External Connectors, Delinea Secret Server, Passwordstate, 1Password, Vault / OpenBao, Windows Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connection Engine and Protocols | RDP or PuTTY-based connection configured with an external credential provider fetches credentials before connecting. |

**Effects**

| node | what |
| --- | --- |
| Connection Engine and Protocols | Username, password, domain, or temporary SSH private key is populated for the session. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Connection Engine and Protocols | External Connectors | secret reference ID, mount, and role | chiama | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:719 | ExternalConnectors.DSS.SecretServerInterface.FetchSecretFromServer |
| 2 | Windows Registry | External Connectors | saved vault server URL and SSO preference | legge | ExternalConnectors/DSS/SecretServerInterface.cs:42 | key.GetValue("URL") |
| 3 | External Connectors | Delinea Secret Server | OAuth2 token and secret lookup request | chiama | ExternalConnectors/DSS/SecretServerInterface.cs:153 | client.GetSecretAsync(false, true, secretID, null) |
| 4 | External Connectors | Passwordstate | REST password lookup with APIKey/OTP or Windows auth | chiama | ExternalConnectors/CPS/PasswordstateInterface.cs:174 | client.GetStringAsync(url) |
| 5 | External Connectors | 1Password | op.exe item get CLI request | chiama | ExternalConnectors/OP/OnePasswordCli.cs:114 | RunCommand(OnePasswordCliExecutable, args, out var output, out var error) |
| 6 | External Connectors | Vault / OpenBao | KV secret, OpenLDAP credential, or SSH OTP request | chiama | ExternalConnectors/VO/VaultOpenbao.cs:64 | vaultClient.V1.Secrets.SSH.GetCredentialsAsync |

### Edit and persist connections to XML, SQL database, or encrypted SQLite profile

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Desktop User, Connection Config Panel, Connections Auto-Save Timer, Connections and Persistence Service, Connections XML Store, SQL Connections Database, Microsoft SQL Server, MySQL, Local SQLite Stores, Connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connection Config Panel | Desktop User edits connection settings or triggers File > Save. |
| orario | Connections Auto-Save Timer | Periodic auto-save timer saves modified connections asynchronously. |

**Effects**

| node | what |
| --- | --- |
| Connections XML Store | Encrypted or plain confCons.xml is written atomically with rolling backup. |
| SQL Connections Database | tblCons, tblRoot, and tblUpdate rows are updated for multi-user sync. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Connection Config Panel | edited connection properties | attiva | mRemoteNG/UI/Window/ConfigWindow.cs:576 | Runtime.ConnectionsService.SaveConnectionsAsync(); |
| 2 | Connection Config Panel | Connections and Persistence Service | connection tree save request | chiama | mRemoteNG/Config/Connections/SaveConnectionsOnEdit.cs:55 | _connectionsService.SaveConnectionsAsync(propertyName); |
| 3 | Connections Auto-Save Timer | Connections and Persistence Service | scheduled asynchronous save trigger | chiama | mRemoteNG/UI/Forms/frmMain.cs:654 | Runtime.ConnectionsService.SaveConnectionsAsync(); |
| 4 | Connections and Persistence Service | Connections XML Store | serialized confCons.xml document | scrive | mRemoteNG/Config/Connections/XmlConnectionsSaver.cs:52 | fileDataProvider.Save(xml); |
| 5 | Connections and Persistence Service | SQL Connections Database | serialized connection rows and LastUpdate timestamp | scrive | mRemoteNG/Config/Connections/SqlConnectionsSaver.cs:79 | UpdateConnectionsTable(rootTreeNode, dbConnector); |
| 6 | SQL Connections Database | Microsoft SQL Server | transactional tblCons upsert via SqlDataAdapter | scrive | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:61 | dataAdapter.Update(dataTable); |
| 7 | SQL Connections Database | MySQL | transactional tblCons upsert via MySqlDataAdapter | scrive | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:75 | dataAdapter.Update(dataTable); |
| 8 | Connections and Persistence Service | Local SQLite Stores | encrypted serialized connection XML in connections.profile.db | scrive | mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs:107 | command.ExecuteNonQuery(); |
| 9 | Connection | Connections XML Store | XML serialization of the same Connection entity | stessa informazione | mRemoteNG/Config/Serializers/ConnectionSerializers/Xml/XmlConnectionNodeSerializer28.cs:159 | VaultOpenbaoMount |

### Multi-user SQL connection synchronization

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | SQL Connections Synchronizer, SQL Connections Database, Connections and Persistence Service, Connection Tree Window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | SQL Connections Synchronizer | 3-second timer checks tblUpdate for changes committed by other mRemoteNG users. |

**Effects**

| node | what |
| --- | --- |
| Connection Tree Window | Connection tree reloads with the latest shared SQL connection records. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SQL Connections Database | SQL Connections Synchronizer | LastUpdate timestamp from tblUpdate | legge | mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs:81 | lastUpdateInDb = Convert.ToDateTime(sqlReader["LastUpdate"]); |
| 2 | SQL Connections Synchronizer | Connections and Persistence Service | reload SQL connections trigger | chiama | mRemoteNG/Config/Connections/Multiuser/RemoteConnectionsSyncronizer.cs:39 | Runtime.ConnectionsService.LoadConnections(true, false, ""); |
| 3 | SQL Connections Database | Connections and Persistence Service | updated tblCons connection rows | legge | mRemoteNG/Config/Connections/SqlConnectionsLoader.cs:51 | System.Data.DataTable dataTable = dataProvider.Load(); |
| 4 | Connections and Persistence Service | Connection Tree Window | ConnectionsLoaded event with refreshed ConnectionTreeModel | trasferisce | mRemoteNG/Connection/ConnectionsService.cs:170 | RaiseConnectionsLoadedEvent( |

### Import connections from Active Directory, external files, and export to XML/CSV

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Desktop User, Active Directory Import Window, Connection Tree Window, Export and Password Dialogs, Connections and Persistence Service, Active Directory, Connections XML Store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Active Directory Import Window | Desktop User selects an Active Directory OU and clicks Import. |
| controllo dell'interfaccia | Connection Tree Window | Desktop User chooses Import from File or Export to File from the tree context menu. |

**Effects**

| node | what |
| --- | --- |
| Connections and Persistence Service | Discovered AD computers or file entries are added to the connection tree, or selected nodes are written to an exported XML/CSV file. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Active Directory Import Window | selected LDAP organizational unit path | attiva | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs:54 | Import.ImportFromActiveDirectory( |
| 2 | Active Directory Import Window | Connections and Persistence Service | AD import request | chiama | mRemoteNG/App/Import.cs:121 | ActiveDirectoryImporter.Import(ldapPath, importDestinationContainer, importSubOu); |
| 3 | Active Directory | Connections and Persistence Service | LDAP computer objects (cn, dNSHostName, Description) | legge | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs:97 | SearchResultCollection ldapResults = ldapSearcher.FindAll(); |
| 4 | Desktop User | Connection Tree Window | import/export context menu selection | attiva | mRemoteNG/UI/Controls/ConnectionContextMenu.cs:1058 | Export.ExportToFile( |
| 5 | Connection Tree Window | Export and Password Dialogs | selected folder or connection export scope | chiama | mRemoteNG/App/Export.cs:42 | if (exportForm.ShowDialog(FrmMain.Default) != DialogResult.OK) |
| 6 | Export and Password Dialogs | Connections and Persistence Service | export format, save filter, and output file path | chiama | mRemoteNG/App/Export.cs:68 | SaveExportFile(exportForm.FileName, exportForm.SaveFormat, saveFilter, exportTarget); |
| 7 | Connections and Persistence Service | Connections XML Store | exported XML or CSV file | scrive | mRemoteNG/App/Export.cs:111 | fileDataProvider.Save(serializedData); |

### Scan network ports and import discovered hosts via Port Scan plugin

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop User, Main Workspace, Plugin Host, Port Scan Plugin, Remote Hosts, Connections and Persistence Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Main Workspace | Desktop User opens Tools > Port Scan, scans an IP/port range, and imports open hosts. |

**Effects**

| node | what |
| --- | --- |
| Connections and Persistence Service | Discovered hosts are added as new connections in the active tree container. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Main Workspace | Tools menu click for Port Scan plugin | attiva | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs:91 | Runtime.PluginService.ShowToolWindow(plugin.Id); |
| 2 | Main Workspace | Plugin Host | open plugin tool window request | chiama | mRemoteNG/Plugins/PluginService.cs:308 | public void ShowToolWindow(string pluginId |
| 3 | Plugin Host | Port Scan Plugin | tool window control instantiation | chiama | mRemoteNG.Plugins.PortScan/PortScanPlugin.cs:40 | return new PortScanControl( |
| 4 | Port Scan Plugin | Remote Hosts | TCP port connection probes across IP range | chiama | mRemoteNG.Plugins.PortScan/PortScanControl.cs:269 | await _portScanService.ScanAsync( |
| 5 | Port Scan Plugin | Plugin Host | PluginConnectionRequest list to import | chiama | mRemoteNG.Plugins.PortScan/PortScanControl.cs:348 | _pluginContext.Connections.ImportConnections(requests); |
| 6 | Plugin Host | Connections and Persistence Service | batched addition of imported ConnectionInfo nodes | chiama | mRemoteNG/Plugins/PluginConnectionImportService.cs:28 | App.Runtime.ConnectionsService.BatchedSavingContext() |

### Upload files over SCP or SFTP via SSH File Transfer plugin

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop User, Connection Sessions Panel, Plugin Host, SSH File Transfer Plugin, Remote Hosts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Connection Sessions Panel | Desktop User invokes Transfer File from an active SSH connection tab and starts a file upload. |

**Effects**

| node | what |
| --- | --- |
| Remote Hosts | Local file is transferred to the remote host via SCP or SFTP. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Connection Sessions Panel | SSH File Transfer tool invocation | attiva | mRemoteNG/UI/Window/ConnectionWindow.cs:643 | Runtime.PluginService.ShowToolWindow("mRp.SshTransfer", connectionInfo); |
| 2 | Connection Sessions Panel | Plugin Host | show mRp.SshTransfer tool window with active connection context | chiama | mRemoteNG/Plugins/PluginService.cs:327 | plugin.OnBeforeShow( |
| 3 | Plugin Host | SSH File Transfer Plugin | selected connection host, port, and username | trasferisce | mRemoteNG.Plugins.SshTransfer/SshTransferPlugin.cs:52 | PopulateFromConnection(connection); |
| 4 | SSH File Transfer Plugin | Remote Hosts | SCP/SFTP connection and uploaded file stream | trasferisce | mRemoteNG.Plugins.SshTransfer/SshTransferControl.cs:207 | _transfer.Upload(); |

### Configure and launch external desktop tools

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop User, External Tools Window, External Tools Runner, App Config and Log Files, Connection Engine and Protocols |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | External Tools Window | Desktop User defines, saves, or launches an external desktop tool. |

**Effects**

| node | what |
| --- | --- |
| App Config and Log Files | External tool definitions are persisted to extApps.xml. |
| Connection Engine and Protocols | External application starts either standalone or embedded in a ConnectionTab. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | External Tools Window | external tool configuration or launch action | attiva | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs:106 | AppWindows.Show(WindowType.ExternalApps); |
| 2 | External Tools Window | External Tools Runner | save or start ExternalTool | chiama | mRemoteNG/UI/Window/ExternalToolsWindow.cs:198 | _externalAppsSaver.Save(Runtime.ExternalToolsService.ExternalTools); |
| 3 | External Tools Runner | App Config and Log Files | serialized extApps.xml | scrive | mRemoteNG/Config/Settings/ExternalAppsSaver.cs:16 | public void Save(IEnumerable<ExternalTool> externalTools) |
| 4 | External Tools Runner | Connection Engine and Protocols | integrated external app connection request | chiama | mRemoteNG/Tools/ExternalTool.cs:261 | Runtime.ConnectionInitiator.OpenConnection(newConnectionInfo); |

### Configure application options, themes, plugins, and logging

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale, tecnico |
| nodes | Desktop User, Options Window, Settings and Logging, Notifications and Error Window, App Config and Log Files, Remote Syslog Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Options Window | Desktop User changes preferences in Options (SQL, security, updates, plugins, notifications, syslog). |

**Effects**

| node | what |
| --- | --- |
| App Config and Log Files | Updated settings are saved and log4net file logging writes to mRemoteNG.log. |
| Remote Syslog Server | When syslog forwarding is enabled, log4net sends UDP RFC 3164 messages to the configured host. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Options Window | updated application options | attiva | mRemoteNG/App/AppWindows.cs:485 | OptionsFormWindow = new OptionsWindow(); |
| 2 | Options Window | Settings and Logging | notification log path and syslog reconfiguration | chiama | mRemoteNG/UI/Forms/OptionsPages/NotificationsPage.cs:144 | Logger.Instance.SetLogPath( |
| 3 | Notifications and Error Window | Settings and Logging | application log messages via TextLogMessageWriter | chiama | mRemoteNG/Messages/MessageWriters/TextLogMessageWriter.cs:12 | public void Write(IMessage message) |
| 4 | Settings and Logging | App Config and Log Files | rolling log lines to mRemoteNG.log | scrive | mRemoteNG/App/Logger.cs:62 | storedFileAppender.File = path; |
| 5 | Settings and Logging | Remote Syslog Server | UDP RFC 3164 syslog log entries | trasferisce | mRemoteNG/App/Logger.cs:104 | root.AddAppender(appender); |

### Check for application updates, verify package, and launch installer

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, funzionale |
| nodes | Desktop User, Update Window, App Updater, mRemoteNG Update Server, Windows PC |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Update Window | Desktop User opens Help > Check for Updates or startup update check runs on schedule. |

**Effects**

| node | what |
| --- | --- |
| Windows PC | Authenticode- and SHA-512-verified MSI installer is downloaded and launched on shutdown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop User | Update Window | check for updates and download request | attiva | mRemoteNG/UI/Window/UpdateWindow.cs:88 | await CheckForUpdateAsync(); |
| 2 | Update Window | App Updater | update metadata and download commands | chiama | mRemoteNG/UI/Window/UpdateWindow.cs:147 | await _appUpdate.GetUpdateInfoAsync(); |
| 3 | mRemoteNG Update Server | App Updater | channel update descriptor, changelog, and MSI/ZIP package | legge | mRemoteNG/App/Checks/AppUpdater.cs:228 | _httpClient.GetStringAsync(UpdateChannelInfo.GetUpdateChannelInfo() |
| 4 | App Updater | Windows PC | verified update installer process launch on exit | attiva | mRemoteNG/App/Shutdown.cs:129 | Process.Start(new ProcessStartInfo(_updateFilePath) |

### Nightly build, packaging, GitHub release, and Reddit announcement

| field | value |
| --- | --- |
| area | comunicazioni |
| types | devops |
| nodes | Release Maintainer, GitHub, NuGet, mRemoteNG Desktop App, Windows Installer, Reddit, Read The Docs, Renovate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | Maintainer pushes a commit containing 'NB release' or dispatches Build_mR-NB.yml / post_2_Reddit.yml. |

**Effects**

| node | what |
| --- | --- |
| GitHub | Framework-dependent and self-contained x64/ARM64 ZIP archives are published as a GitHub Release. |
| Reddit | Release post is submitted to the configured subreddit. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Release Maintainer | GitHub | workflow dispatch or NB release push | attiva | .github/workflows/Build_mR-NB.yml:54 | github.event_name == 'workflow_dispatch' |
| 2 | NuGet | GitHub | .NET NuGet dependency packages | legge | .github/workflows/Build_mR-NB.yml:150 | dotnet restore $projectPath |
| 3 | GitHub | mRemoteNG Desktop App | T4 template generation and MSBuild Release/Self-Contained builds | usa | .github/workflows/Build_mR-NB.yml:157 | & "$env:MSBUILD_EXE" "$Env:GITHUB_WORKSPACE\mRemoteNG\mRemoteNG.csproj" |
| 4 | mRemoteNG Desktop App | Windows Installer | harvested x64 application binaries packaged into MSI | trasferisce | mRemoteNGInstaller/Installer/Installer.wixproj:12 | HarvestPath=$(MSBuildProjectDirectory)\..\..\mRemoteNG\bin\x64\$(Configuration) |
| 5 | GitHub | Reddit | OAuth2 token exchange and subreddit announcement post | chiama | .github/workflows/post_2_Reddit.yml:47 | https://oauth.reddit.com/api/submit |
| 6 | GitHub | Read The Docs | Sphinx documentation source from mRemoteNGDocumentation | trasferisce | .readthedocs.yaml:10 | configuration: mRemoteNGDocumentation/conf.py |
| 7 | Renovate | GitHub | automated dependency update pull requests | chiama | renovate.json:1 | { |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| dotnet-project | mRemoteNG | mRemoteNG/mRemoteNG.csproj |
| dotnet-project | ExternalConnectors | ExternalConnectors/ExternalConnectors.csproj |
| dotnet-project | mRemoteNG.PluginContracts | mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj |
| dotnet-project | ObjectListView | ObjectListView/ObjectListView.NetCore.csproj |
| dotnet-project | mRemoteNGTests | mRemoteNGTests/mRemoteNGTests.csproj |
| dotnet-project | mRemoteNGSpecs | mRemoteNGSpecs/mRemoteNGSpecs.csproj |
| dotnet-project | mRemoteNGInstaller/CustomActions | mRemoteNGInstaller/CustomActions/CustomActions.csproj |
| msbuild-project | mRemoteNGInstaller/Installer | mRemoteNGInstaller/Installer/Installer.wixproj |
| dotnet-project | mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj |
| dotnet-project | mRemoteNG.Plugins.AWS | mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj |
| dotnet-project | mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj |
| dotnet-project | mRemoteNG.Plugins.MultiAddress | mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj |
| dotnet-project | mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj |
| dotnet-project | mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mRemoteNG | mRemoteNG | dotnet | mRemoteNG/mRemoteNG.csproj |  | csharp, xml, json | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG/mRemoteNG.csproj:11"}]` | csharp, dotnet, winforms, wpf, dockpanelsuite, objectlistview, webview2, mstsc-activex, rdp, vnc, ssh-net, putty, bouncycastle, microsoft-data-sqlclient, mssql, mysql-data, mysql, microsoft-data-sqlite, sqlite, system-data-odbc, log4net, newtonsoft-json, consolecontrol, zxcvbn-core, wmi, ldap, win32 | `{"command": "mRemoteNG\\bin\\x64\\Debug\\mRemoteNG.exe", "declared_in": "mRemoteNG/mRemoteNG.csproj:10", "surface": "windows"}` |  |
| ExternalConnectors | ExternalConnectors | dotnet | ExternalConnectors/ExternalConnectors.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "ExternalConnectors/ExternalConnectors.csproj:3"}]` | csharp, dotnet, winforms, aws-sdk-ec2, vaultsharp, bouncycastle, newtonsoft-json, nswag, 1password-cli, win32-registry |  |  |
| mRemoteNG.PluginContracts | mRemoteNG.PluginContracts | dotnet | mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj:3"}]` | csharp, dotnet, winforms |  |  |
| ObjectListView.NetCore | ObjectListView | dotnet | ObjectListView/ObjectListView.NetCore.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "ObjectListView/ObjectListView.NetCore.csproj:3"}]` | csharp, dotnet, winforms, objectlistview |  |  |
| mRemoteNGTests | mRemoteNGTests | dotnet | mRemoteNGTests/mRemoteNGTests.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNGTests/mRemoteNGTests.csproj:3"}]` | csharp, dotnet, nunit, nsubstitute, coverlet, microsoft-testing-platform, sqlite, bouncycastle, opentelemetry |  | `{"command": "dotnet test mRemoteNGTests/mRemoteNGTests.csproj", "declared_in": "mRemoteNGTests/mRemoteNGTests.csproj:26", "runner": "nunit", "source": "convention"}` |
| mRemoteNGSpecs | mRemoteNGSpecs | dotnet | mRemoteNGSpecs/mRemoteNGSpecs.csproj |  | csharp, gherkin, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNGSpecs/mRemoteNGSpecs.csproj:4"}]` | csharp, dotnet, winforms, nunit, specflow |  | `{"command": "dotnet test mRemoteNGSpecs/mRemoteNGSpecs.csproj", "declared_in": "mRemoteNGSpecs/mRemoteNGSpecs.csproj:22", "runner": "nunit", "source": "convention"}` |
| CustomActions | mRemoteNGInstaller/CustomActions | dotnet | mRemoteNGInstaller/CustomActions/CustomActions.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net481", "declared_in": "mRemoteNGInstaller/CustomActions/CustomActions.csproj:3"}]` | csharp, dotnet-framework, wix-dtf, windows-installer |  |  |
| Installer | mRemoteNGInstaller/Installer | msbuild | mRemoteNGInstaller/Installer/Installer.wixproj |  | xml, xslt | `[{"tool": "wix", "version": "7.0.0", "declared_in": "mRemoteNGInstaller/Installer/Installer.wixproj:1"}]` | wix-toolset, windows-installer, msbuild, xslt |  |  |
| mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan | dotnet | mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj:3"}]` | csharp, dotnet, winforms, tcp-sockets |  |  |
| mRemoteNG.Plugins.AWS | mRemoteNG.Plugins.AWS | dotnet | mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj:3"}]` | csharp, dotnet, winforms, aws-ec2 |  |  |
| mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.SshTransfer | dotnet | mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj:3"}]` | csharp, dotnet, winforms, ssh-net, scp, sftp |  |  |
| mRemoteNG.Plugins.MultiAddress | mRemoteNG.Plugins.MultiAddress | dotnet | mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj:3"}]` | csharp, dotnet, winforms, dns |  |  |
| mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.Plugins.PortScan.Tests | dotnet | mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj:3"}]` | csharp, dotnet, nunit, coverlet |  | `{"command": "dotnet test mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj", "declared_in": "mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj:15", "runner": "nunit", "source": "convention"}` |
| mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.Plugins.MultiAddress.Tests | dotnet | mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj |  | csharp, xml | `[{"tool": "dotnet", "version": "net11.0-windows10.0.26100.0", "declared_in": "mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj:3"}]` | csharp, dotnet, nunit, nsubstitute, coverlet |  | `{"command": "dotnet test mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj", "declared_in": "mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj:16", "runner": "nunit", "source": "convention"}` |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| project_reference | mRemoteNG | ExternalConnectors | mRemoteNG/mRemoteNG.csproj:541 |
| project_reference | mRemoteNG | mRemoteNG.PluginContracts | mRemoteNG/mRemoteNG.csproj:542 |
| project_reference | mRemoteNG | ObjectListView.NetCore | mRemoteNG/mRemoteNG.csproj:543 |
| project_reference | mRemoteNGTests | mRemoteNG | mRemoteNGTests/mRemoteNGTests.csproj:55 |
| interop_assembly_reference | mRemoteNGTests | mRemoteNG | mRemoteNGTests/mRemoteNGTests.csproj:60 |
| project_reference | mRemoteNGSpecs | mRemoteNG | mRemoteNGSpecs/mRemoteNGSpecs.csproj:25 |
| project_reference | Installer | CustomActions | mRemoteNGInstaller/Installer/Installer.wixproj:24 |
| build_output_harvest | Installer | mRemoteNG | mRemoteNGInstaller/Installer/Installer.wixproj:12 |
| project_reference | mRemoteNG.Plugins.PortScan | mRemoteNG.PluginContracts | mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj:14 |
| project_reference | mRemoteNG.Plugins.AWS | ExternalConnectors | mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj:14 |
| project_reference | mRemoteNG.Plugins.AWS | mRemoteNG.PluginContracts | mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj:15 |
| project_reference | mRemoteNG.Plugins.SshTransfer | mRemoteNG.PluginContracts | mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj:18 |
| project_reference | mRemoteNG.Plugins.MultiAddress | mRemoteNG.PluginContracts | mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj:13 |
| project_reference | mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.PluginContracts | mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj:27 |
| project_reference | mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj:28 |
| project_reference | mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.PluginContracts | mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj:28 |
| project_reference | mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.Plugins.MultiAddress | mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj:29 |
| runtime_plugin_load | mRemoteNG | mRemoteNG.Plugins.PortScan | mRemoteNG/Plugins/PluginService.cs:152 |
| runtime_plugin_load | mRemoteNG | mRemoteNG.Plugins.AWS | mRemoteNG/Plugins/PluginService.cs:152 |
| runtime_plugin_load | mRemoteNG | mRemoteNG.Plugins.SshTransfer | mRemoteNG/Plugins/PluginService.cs:152 |
| runtime_plugin_load | mRemoteNG | mRemoteNG.Plugins.MultiAddress | mRemoteNG/Plugins/PluginService.cs:152 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | mRemoteNG/mRemoteNG.csproj:137, mRemoteNG/Config/DatabaseConnectors/MSSqlDatabaseConnector.cs, mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:28 | microsoft-sql-server | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Load, mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Save, mRemoteNG/Config/Connections/SqlConnectionsLoader.cs::SqlConnectionsLoader.Load, mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.Save, mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs::SqlConnectionsUpdateChecker.IsUpdateAvailable |  |
|  | database | mRemoteNG/mRemoteNG.csproj:142, mRemoteNG/Config/DatabaseConnectors/MySqlDatabaseConnector.cs, mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:26 | mysql | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Load, mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Save, mRemoteNG/Config/Connections/SqlConnectionsLoader.cs::SqlConnectionsLoader.Load, mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.Save, mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs::SqlConnectionsUpdateChecker.IsUpdateAvailable |  |
|  | database | mRemoteNG/mRemoteNG.csproj:138, mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:18, mRemoteNG/Config/Settings/Store/SettingsStoreInitializer.cs:22 | sqlite | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.Authenticate, mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs::EncryptedSqliteConnectionProfileProvider.Load, mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs::EncryptedSqliteConnectionProfileProvider.Save, mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.Get, mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.Set |  |
| Active Directory | servizio o API | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs:92, mRemoteNG/Tools/ADhelper.cs:26 |  | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs::ActiveDirectoryDeserializer.ImportComputers, mRemoteNG/Tools/ADhelper.cs::AdHelper |  |
| Delinea Secret Server | servizio o API | ExternalConnectors/DSS/SecretServerInterface.cs:145, ExternalConnectors/DSS/SecretServerInterface.cs:316 |  | ExternalConnectors/DSS/SecretServerInterface.cs::SecretServerInterface.FetchSecretFromServer, mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs::RdpProtocol, mRemoteNG/Connection/Protocol/PuttyBase.cs::PuttyBase |  |
| Passwordstate | servizio o API | ExternalConnectors/CPS/PasswordstateInterface.cs:150, ExternalConnectors/CPS/PasswordstateInterface.cs:166 |  | ExternalConnectors/CPS/PasswordstateInterface.cs::PasswordstateInterface.FetchSecretFromServer, mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs::RdpProtocol, mRemoteNG/Connection/Protocol/PuttyBase.cs::PuttyBase |  |
|  | servizio o API | ExternalConnectors/OP/OnePasswordCli.cs:15, ExternalConnectors/OP/OnePasswordCli.cs:114 | 1password | ExternalConnectors/OP/OnePasswordCli.cs::OnePasswordCli.ReadPassword, ExternalConnectors/OP/OnePasswordCli.cs::OnePasswordCli.ReadPasswordAsync, mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs::RdpProtocol, mRemoteNG/Connection/Protocol/PuttyBase.cs::PuttyBase |  |
|  | servizio o API | ExternalConnectors/ExternalConnectors.csproj:22, ExternalConnectors/VO/VaultOpenbao.cs:29 | hashicorp_vault | ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.ReadOtpSSH, ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.ReadPasswordSSH, ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.ReadPasswordRDP, mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs::RdpProtocol, mRemoteNG/Connection/Protocol/PuttyBase.cs::PuttyBase |  |
|  | servizio o API | ExternalConnectors/ExternalConnectors.csproj:19, ExternalConnectors/AWS/EC2FetchDataService.cs:40 | aws.ec2 | ExternalConnectors/AWS/EC2FetchDataService.cs::EC2FetchDataService.GetEC2InstanceDataAsync, mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs::AwsConnectionPlugin.ResolveAsync |  |
| mRemoteNG Update Server | servizio o API | mRemoteNG/Properties/OptionsUpdatesPage.settings:12, mRemoteNG/App/Info/UpdateChannelInfo.cs:70 |  | mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.GetUpdateInfoAsync, mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.DownloadUpdateAsync, mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.GetChangeLogAsync | https://mremoteng.org/ |
| Remote Syslog Server | servizio o API | mRemoteNG/App/Logger.cs:103, mRemoteNG/App/Logger.cs:139 |  | mRemoteNG/App/Logger.cs::Logger.ConfigureSyslog, mRemoteNG/App/Logger.cs::Logger.BuildSyslogAppender |  |
| Remote Hosts | servizio o API | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:232, mRemoteNG/Connection/Protocol/PuttyBase.cs:621, mRemoteNG/Connection/Protocol/VNC/Connection.Protocol.VNC.cs:66, mRemoteNG/Connection/Protocol/Http/Connection.Protocol.HTTPBase.cs:129, mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs:46, mRemoteNG.Plugins.PortScan/PortScanService.cs:32, mRemoteNG/Tools/WakeOnLan.cs:91 |  | mRemoteNG/Connection/ConnectionInitiator.cs::ConnectionInitiator.OpenConnection, mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs::SecureTransferService.Upload, mRemoteNG.Plugins.PortScan/PortScanService.cs::PortScanService.ScanAsync, mRemoteNG/Tools/WakeOnLan.cs::WakeOnLan |  |
|  | servizio o API | .github/workflows/Build_mR-NB.yml:396, mRemoteNG/UI/Forms/FrmAbout.cs:78 | github | .github/workflows/Build_mR-NB.yml, mRemoteNG/UI/Forms/FrmAbout.cs::frmAbout |  |
|  | servizio o API | Directory.Packages.props, .github/workflows/Build_mR-NB.yml:150 | nuget | .github/workflows/Build_mR-NB.yml |  |
|  | servizio o API | .github/workflows/post_2_Reddit.yml:31, .github/workflows/post_2_Reddit.yml:47 | reddit | .github/workflows/post_2_Reddit.yml | https://oauth.reddit.com/api/submit |
|  | servizio o API | .readthedocs.yaml:10 | readthedocs | .readthedocs.yaml |  |
|  | servizio o API | renovate.json:1 | renovate | renovate.json |  |

## 9. Entry points

### main

| kind | module | symbol | at |
| --- | --- | --- | --- |
| winforms_desktop_entry | mRemoteNG | mRemoteNG/App/ProgramRoot.cs::ProgramRoot.Main | mRemoteNG/App/ProgramRoot.cs:38 |

### window

| kind | module | symbol | at |
| --- | --- | --- | --- |
| main_window | mRemoteNG | mRemoteNG/UI/Forms/frmMain.cs::FrmMain | mRemoteNG/UI/Forms/frmMain.cs:47 |
| wpf_splash_window | mRemoteNG | mRemoteNG/UI/Forms/FrmSplashScreenNew.xaml.cs::FrmSplashScreenNew | mRemoteNG/UI/Forms/FrmSplashScreenNew.xaml.cs:11 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/ConnectionTreeWindow.cs::ConnectionTreeWindow | mRemoteNG/UI/Window/ConnectionTreeWindow.cs:28 |
| dock_document_panel | mRemoteNG | mRemoteNG/UI/Window/ConnectionWindow.cs::ConnectionWindow | mRemoteNG/UI/Window/ConnectionWindow.cs:31 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/ConfigWindow.cs::ConfigWindow | mRemoteNG/UI/Window/ConfigWindow.cs:24 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/OptionsWindow.cs::OptionsWindow | mRemoteNG/UI/Window/OptionsWindow.cs:13 |
| options_host_form | mRemoteNG | mRemoteNG/UI/Forms/frmOptions.cs::FrmOptions | mRemoteNG/UI/Forms/frmOptions.cs:19 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs::ActiveDirectoryImportWindow | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs:14 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/ExternalToolsWindow.cs::ExternalToolsWindow | mRemoteNG/UI/Window/ExternalToolsWindow.cs:18 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/UpdateWindow.cs::UpdateWindow | mRemoteNG/UI/Window/UpdateWindow.cs:20 |
| dock_window | mRemoteNG | mRemoteNG/UI/Window/ErrorAndInfoWindow.cs::ErrorAndInfoWindow | mRemoteNG/UI/Window/ErrorAndInfoWindow.cs:19 |
| modal_dialog | mRemoteNG | mRemoteNG/UI/Forms/FrmExport.cs::FrmExport | mRemoteNG/UI/Forms/FrmExport.cs:16 |
| modal_dialog | mRemoteNG | mRemoteNG/UI/Forms/FrmPassword.cs::FrmPassword | mRemoteNG/UI/Forms/FrmPassword.cs:16 |
| modal_dialog | mRemoteNG | mRemoteNG/UI/Forms/ProfileSelectionDialog.cs::ProfileSelectionDialog | mRemoteNG/UI/Forms/ProfileSelectionDialog.cs:9 |
| modal_dialog | mRemoteNG | mRemoteNG/UI/Forms/FrmUnhandledException.cs::FrmUnhandledException | mRemoteNG/UI/Forms/FrmUnhandledException.cs:14 |
| modal_dialog | mRemoteNG | mRemoteNG/UI/Forms/frmChoosePanel.cs::FrmChoosePanel | mRemoteNG/UI/Forms/frmChoosePanel.cs:11 |
| modal_dialog | ExternalConnectors | ExternalConnectors/AWS/AWSConnectionForm.cs::AWSConnectionForm | ExternalConnectors/AWS/AWSConnectionForm.cs:3 |
| modal_dialog | ExternalConnectors | ExternalConnectors/CPS/CPSConnectionForm.cs::CPSConnectionForm | ExternalConnectors/CPS/CPSConnectionForm.cs:3 |
| modal_dialog | ExternalConnectors | ExternalConnectors/DSS/SSConnectionForm.cs::SSConnectionForm | ExternalConnectors/DSS/SSConnectionForm.cs:3 |
| modal_dialog | ExternalConnectors | ExternalConnectors/VO/VaultOpenbaoConnectionForm.cs::VaultOpenbaoConnectionForm | ExternalConnectors/VO/VaultOpenbaoConnectionForm.cs:3 |
| plugin_tool_window | mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan/PortScanControl.cs::PortScanControl | mRemoteNG.Plugins.PortScan/PortScanPlugin.cs:40 |
| plugin_tool_window | mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.SshTransfer/SshTransferControl.cs::SshTransferControl | mRemoteNG.Plugins.SshTransfer/SshTransferPlugin.cs:44 |

### plugin

| module | symbol | at | id |
| --- | --- | --- | --- |
| mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan/PortScanPlugin.cs::PortScanPlugin | mRemoteNG.Plugins.PortScan/PortScanPlugin.cs:7 | mRp.PortScan |
| mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.SshTransfer/SshTransferPlugin.cs::SshTransferPlugin | mRemoteNG.Plugins.SshTransfer/SshTransferPlugin.cs:7 | mRp.SshTransfer |
| mRemoteNG.Plugins.AWS | mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs::AwsConnectionPlugin | mRemoteNG.Plugins.AWS/AwsConnectionPlugin.cs:9 | mRp.AWS |
| mRemoteNG.Plugins.MultiAddress | mRemoteNG.Plugins.MultiAddress/MultiAddressPlugin.cs::MultiAddressPlugin | mRemoteNG.Plugins.MultiAddress/MultiAddressPlugin.cs:12 | mRp.MultiAddress |

### action

| module | label | in | at | does |
| --- | --- | --- | --- | --- |
| mRemoteNG | Open connection from tree | mRemoteNG/UI/Window/ConnectionTreeWindow.cs | mRemoteNG/UI/Window/ConnectionTreeWindow.cs:394 | opens selected connection via ConnectionInitiator.OpenConnection |
| mRemoteNG | Quick Connect | mRemoteNG/UI/Controls/QuickConnectToolStrip.cs | mRemoteNG/UI/Controls/QuickConnectToolStrip.cs:191 | parses host/user/port and opens an ad-hoc protocol session |
| mRemoteNG | New Connection File | mRemoteNG/UI/Menu/msMain/FileMenu.cs | mRemoteNG/UI/Menu/msMain/FileMenu.cs:138 | creates and loads a new confCons.xml file |
| mRemoteNG | Open Connection File | mRemoteNG/UI/Menu/msMain/FileMenu.cs | mRemoteNG/UI/Menu/msMain/FileMenu.cs:151 | loads a user-selected XML connection file |
| mRemoteNG | Save Connection File | mRemoteNG/UI/Menu/msMain/FileMenu.cs | mRemoteNG/UI/Menu/msMain/FileMenu.cs:171 | saves the active connection tree asynchronously |
| mRemoteNG | Import from File | mRemoteNG/UI/Controls/ConnectionContextMenu.cs | mRemoteNG/UI/Controls/ConnectionContextMenu.cs:1026 | imports XML, CSV, RDP, RDG, PuTTY CM, SecureCRT, or RoyalTS files |
| mRemoteNG | Export to File | mRemoteNG/UI/Controls/ConnectionContextMenu.cs | mRemoteNG/UI/Controls/ConnectionContextMenu.cs:1058 | opens FrmExport and writes XML or CSV output |
| mRemoteNG | Import from Active Directory | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs | mRemoteNG/UI/Window/ActiveDirectoryImportWindow.cs:54 | queries LDAP OU and imports computer entries as RDP connections |
| mRemoteNG | Check for Updates | mRemoteNG/UI/Window/UpdateWindow.cs | mRemoteNG/UI/Window/UpdateWindow.cs:86 | fetches channel descriptor and changelog from mremoteng.org |
| mRemoteNG | Download Update | mRemoteNG/UI/Window/UpdateWindow.cs | mRemoteNG/UI/Window/UpdateWindow.cs:91 | downloads, verifies Authenticode/SHA-512, and queues MSI update |
| mRemoteNG | Open External Tools | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs:104 | shows ExternalToolsWindow to edit and launch desktop tools |
| mRemoteNG | Open Plugin Tool Window | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs | mRemoteNG/UI/Menu/msMain/ToolsMenu.cs:91 | opens a discovered IToolWindowPlugin inside the dock panel |
| mRemoteNG.Plugins.PortScan | Start Port Scan | mRemoteNG.Plugins.PortScan/PortScanControl.cs | mRemoteNG.Plugins.PortScan/PortScanControl.cs:269 | scans TCP ports across an IP range via PortScanService.ScanAsync |
| mRemoteNG.Plugins.PortScan | Import Port Scan Results | mRemoteNG.Plugins.PortScan/PortScanControl.cs | mRemoteNG.Plugins.PortScan/PortScanControl.cs:348 | imports discovered hosts via IConnectionImportService.ImportConnections |
| mRemoteNG.Plugins.SshTransfer | Transfer File over SCP/SFTP | mRemoteNG.Plugins.SshTransfer/SshTransferControl.cs | mRemoteNG.Plugins.SshTransfer/SshTransferControl.cs:207 | uploads a local file to a remote SSH server via SecureTransferService |

### scheduled

| module | symbol | at | interval |
| --- | --- | --- | --- |
| mRemoteNG | mRemoteNG/Config/Connections/Multiuser/RemoteConnectionsSyncronizer.cs::RemoteConnectionsSyncronizer | mRemoteNG/Config/Connections/Multiuser/RemoteConnectionsSyncronizer.cs:24 | 3000ms timer polling tblUpdate |
| mRemoteNG | mRemoteNG/UI/Forms/frmMain.cs::FrmMain.TmrAutoSave_Tick | mRemoteNG/UI/Forms/frmMain.cs:651 | AutoSaveEveryMinutes WinForms timer |
| mRemoteNG | mRemoteNG/App/Startup.cs::Startup.CheckForUpdate | mRemoteNG/App/Startup.cs:80 | CheckForUpdatesFrequencyDays startup check |

### event

| kind | module | symbol | at |
| --- | --- | --- | --- |
| wmi_registry_watcher | mRemoteNG | mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs::PuttySessionsRegistryProvider.StartWatcher | mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs:118 |
| win32_message_hook | mRemoteNG | mRemoteNG/UI/Forms/frmMain.cs::FrmMain.WndProc | mRemoteNG/UI/Forms/frmMain.cs:688 |
| assembly_resolve_hook | mRemoteNG | mRemoteNG/App/ProgramRoot.cs::ProgramRoot.OnAssemblyResolve | mRemoteNG/App/ProgramRoot.cs:166 |

### custom_action

| module | symbol | at |
| --- | --- | --- |
| CustomActions | mRemoteNGInstaller/CustomActions/CustomActions.cs::CustomActions.IsMinimumRdpVersionInstalled | mRemoteNGInstaller/CustomActions/CustomActions.cs:8 |
| CustomActions | mRemoteNGInstaller/CustomActions/CustomActions.cs::CustomActions.IsRdpDtlsUpdateInstalled | mRemoteNGInstaller/CustomActions/CustomActions.cs:18 |
| CustomActions | mRemoteNGInstaller/CustomActions/CustomActions.cs::CustomActions.IsLegacyVersionInstalled | mRemoteNGInstaller/CustomActions/CustomActions.cs:28 |
| CustomActions | mRemoteNGInstaller/CustomActions/CustomActions.cs::CustomActions.UninstallLegacyVersion | mRemoteNGInstaller/CustomActions/CustomActions.cs:46 |

### workflow

| name | module | at |
| --- | --- | --- |
| Build_and_Release_mR-NB_MultiDeploy |  | .github/workflows/Build_mR-NB.yml:1 |
| Post to Reddit via PowerShell |  | .github/workflows/post_2_Reddit.yml:1 |
| Update Changelog After Renovate PR Merge |  | .github/workflows/add_PR_2_chlog.yml:1 |
| Remove other GitHub repo links |  | .github/workflows/filter-links.yml:1 |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| mRemoteNGTests | mRemoteNGTests/App/ProgramRootTests.cs:8 | nunit | representative of 188 test files under mRemoteNGTests/ |
| mRemoteNGSpecs | mRemoteNGSpecs/Features/CredentialRepository.feature:1 | nunit | SpecFlow/NUnit feature (2 feature files under mRemoteNGSpecs/) |
| mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.Plugins.PortScan.Tests/PortScanServiceTests.cs:10 | nunit | representative of 4 test files under mRemoteNG.Plugins.PortScan.Tests/ |
| mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.Plugins.MultiAddress.Tests/MultiAddressPluginTests.cs:13 | nunit |  |

## 10. Routes and their callers

None.

## 11. Calls to external services

| what | caller | at | target | protocol |
| --- | --- | --- | --- | --- |
| reads tblCons connection rows | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Load | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:23 | Microsoft SQL Server / MySQL | SQL |
| commits tblCons updates in a serializable transaction | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Save | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:61 | Microsoft SQL Server | TDS |
| commits tblCons updates in a serializable transaction | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Save | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:75 | MySQL | MySQL |
| polls tblUpdate LastUpdate timestamp every 3 seconds | mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs::SqlConnectionsUpdateChecker.GetLastUpdateTimeFromDbResponse | mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs:77 | Microsoft SQL Server / MySQL | SQL |
| queries organizational units and computer objects | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs::ActiveDirectoryDeserializer.ImportComputers | mRemoteNG/Config/Serializers/MiscSerializers/ActiveDirectoryDeserializer.cs:97 | Active Directory | LDAP/LDAPS |
| requests OAuth2 access token with username/password/OTP | ExternalConnectors/DSS/SecretServerInterface.cs::SecretServerInterface.GetTokenFresh | ExternalConnectors/DSS/SecretServerInterface.cs:316 | Delinea Secret Server | HTTPS |
| fetches secret fields and SSH private key by secret ID | ExternalConnectors/DSS/SecretServerInterface.cs::SecretServerInterface.FetchSecret | ExternalConnectors/DSS/SecretServerInterface.cs:153 | Delinea Secret Server | HTTPS |
| fetches secret JSON from /api/passwords/{id} using APIKey/OTP | ExternalConnectors/CPS/PasswordstateInterface.cs::PasswordstateInterface.FetchDataAPIKeyAuth | ExternalConnectors/CPS/PasswordstateInterface.cs:174 | Passwordstate | HTTPS |
| fetches secret JSON from /winapi/passwords/{id} using Windows auth | ExternalConnectors/CPS/PasswordstateInterface.cs::PasswordstateInterface.FetchDataWinAuth | ExternalConnectors/CPS/PasswordstateInterface.cs:157 | Passwordstate | HTTPS |
| invokes op.exe item get --format json to read credentials and SSH keys | ExternalConnectors/OP/OnePasswordCli.cs::OnePasswordCli.ItemGet | ExternalConnectors/OP/OnePasswordCli.cs:114 | 1Password | CLI (op.exe) |
| requests dynamic SSH OTP credentials via VaultSharp | ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.ReadOtpSSH | ExternalConnectors/VO/VaultOpenbao.cs:64 | Vault / OpenBao | HTTPS |
| reads KV v2 or dynamic/static OpenLDAP credentials via VaultSharp | ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.ReadPasswordRDP | ExternalConnectors/VO/VaultOpenbao.cs:85 | Vault / OpenBao | HTTPS |
| calls EC2 DescribeInstancesAsync to resolve instance public IP | ExternalConnectors/AWS/EC2FetchDataService.cs::EC2FetchDataService.GetEC2IPDataAsync | ExternalConnectors/AWS/EC2FetchDataService.cs:47 | AWS Compute (EC2) | HTTPS |
| fetches update channel descriptor from mremoteng.org | mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.GetUpdateInfoAsync | mRemoteNG/App/Checks/AppUpdater.cs:228 | mRemoteNG Update Server | HTTPS |
| streams MSI or portable ZIP update package | mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.DownloadUpdateAsync | mRemoteNG/App/Checks/AppUpdater.cs:136 | mRemoteNG Update Server | HTTPS |
| probes internet connectivity before opening VC++ redistributable download link | mRemoteNG/App/Checks/InternetConnection.cs::InternetConnection.IsPosible | mRemoteNG/App/Checks/InternetConnection.cs:18 | https://www.microsoft.com | HTTPS |
| forwards log4net application messages to configured remote syslog host | mRemoteNG/App/Logger.cs::Logger.BuildSyslogAppender | mRemoteNG/App/Logger.cs:139 | Remote Syslog Server | UDP (RFC 3164) |
| connects MSTSCLib ActiveX client to remote Windows desktop | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs::RdpProtocol.Connect | mRemoteNG/Connection/Protocol/RDP/RdpProtocol.cs:232 | Remote Hosts | RDP |
| spawns and embeds PuTTYNG.exe session | mRemoteNG/Connection/Protocol/PuttyBase.cs::PuttyBase.Connect | mRemoteNG/Connection/Protocol/PuttyBase.cs:621 | Remote Hosts | SSH/Telnet/rlogin/RAW |
| connects VncSharpCore client to remote VNC server | mRemoteNG/Connection/Protocol/VNC/Connection.Protocol.VNC.cs::ProtocolVNC.Connect | mRemoteNG/Connection/Protocol/VNC/Connection.Protocol.VNC.cs:66 | Remote Hosts | RFB/VNC |
| navigates embedded WebView2 browser tab to remote web endpoint | mRemoteNG/Connection/Protocol/Http/Connection.Protocol.HTTPBase.cs::HTTPBase.Connect | mRemoteNG/Connection/Protocol/Http/Connection.Protocol.HTTPBase.cs:129 | Remote Hosts | HTTP/HTTPS |
| broadcasts Wake-on-LAN magic packet | mRemoteNG/Tools/WakeOnLan.cs::WakeOnLan | mRemoteNG/Tools/WakeOnLan.cs:91 | Remote Hosts | UDP broadcast |
| connects SSH.NET client to upload local files | mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs::SecureTransferService.Connect | mRemoteNG.Plugins.SshTransfer/SecureTransferService.cs:46 | Remote Hosts | SCP/SFTP |
| probes target IP ranges for open remote-management ports | mRemoteNG.Plugins.PortScan/PortScanService.cs::PortScanService.ScanAsync | mRemoteNG.Plugins.PortScan/PortScanService.cs:32 | Remote Hosts | TCP |
| submits release announcement post via Reddit OAuth2 API | .github/workflows/post_2_Reddit.yml | .github/workflows/post_2_Reddit.yml:47 | Reddit | HTTPS |
| publishes combined nightly ZIP release via softprops/action-gh-release | .github/workflows/Build_mR-NB.yml | .github/workflows/Build_mR-NB.yml:396 | GitHub | HTTPS |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sql/tblCons | Microsoft SQL Server or MySQL table storing shared connection tree nodes | mRemoteNG/Config/DataProviders/SqlDataProvider.cs:19 | database | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Save, mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.UpdateConnectionsTable | mRemoteNG/Config/DataProviders/SqlDataProvider.cs::SqlDataProvider.Load, mRemoteNG/Config/Connections/SqlConnectionsLoader.cs::SqlConnectionsLoader.Load |
| sql/tblRoot | Microsoft SQL Server or MySQL table storing root node metadata, protection probe, and schema version | mRemoteNG/Config/Connections/SqlConnectionsSaver.cs:145 | database | mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.Save, mRemoteNG/Config/Serializers/ConnectionSerializers/Sql/SqlDatabaseMetaDataRetriever.cs::SqlDatabaseMetaDataRetriever.WriteDatabaseMetaData | mRemoteNG/Config/Connections/SqlConnectionsLoader.cs::SqlConnectionsLoader.Load, mRemoteNG/Config/Serializers/ConnectionSerializers/Sql/SqlDatabaseMetaDataRetriever.cs::SqlDatabaseMetaDataRetriever.GetDatabaseMetaData |
| sql/tblUpdate | Microsoft SQL Server or MySQL table storing LastUpdate timestamp for multi-user polling | mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs:24 | database | mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.UpdateUpdatesTable | mRemoteNG/Config/Connections/Multiuser/SqlConnectionsUpdateChecker.cs::SqlConnectionsUpdateChecker.GetLastUpdateTimeFromDbResponse |
| sqlite/mremoteng.profiles.db | Local SQLite database storing RBAC user accounts, PBKDF2 password hashes, and connection profile access grants | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:18 | database | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.EnsureFirstRunUsers, mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.AddUser, mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.SetPassword | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.Authenticate, mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs::SqliteUserProfileStore.GetUsers |
| sqlite/connections.profile.db | Encrypted per-profile SQLite database storing serialized connection tree XML in connection_data | mRemoteNG/App/Runtime.cs:115, mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs:55 | database | mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs::EncryptedSqliteConnectionProfileProvider.Save, mRemoteNG/Config/Connections/ProfileConnectionsSaver.cs::ProfileConnectionsSaver.Save | mRemoteNG/Config/UserProfiles/EncryptedSqliteConnectionProfileProvider.cs::EncryptedSqliteConnectionProfileProvider.Load, mRemoteNG/Config/Connections/ProfileConnectionsLoader.cs::ProfileConnectionsLoader.Load |
| sqlite/mremoteng.settings.db | Local SQLite settings database with keystore-wrapped DEK (mremoteng.keystore.json / mremoteng.dpapi.bin) | mRemoteNG/Config/Settings/Store/SettingsStoreInitializer.cs:22, mRemoteNG/Config/Settings/Store/SettingsStoreInitializer.cs:39 | database | mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.Set, mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.Remove | mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.Get, mRemoteNG/Config/Settings/Store/SqliteSettingsStore.cs::SqliteSettingsStore.GetAll |
| filesystem/confCons.xml | Primary local XML connections file with atomic save and rolling backups | mRemoteNG/App/Info/ConnectionsFileInfo.cs:10 | filesystem | mRemoteNG/Config/Connections/XmlConnectionsSaver.cs::XmlConnectionsSaver.Save, mRemoteNG/App/Export.cs::Export.SaveExportFile | mRemoteNG/Config/Connections/XmlConnectionsLoader.cs::XmlConnectionsLoader.Load, mRemoteNG/App/Import.cs::Import.HeadlessFileImport |
| filesystem/pnlLayout.xml | DockPanelSuite layout XML file in SettingsPath | mRemoteNG/App/Info/SettingsFileInfo.cs:18 | filesystem | mRemoteNG/Config/Settings/DockPanelLayoutSaver.cs::DockPanelLayoutSaver.Save | mRemoteNG/Config/Settings/DockPanelLayoutLoader.cs::DockPanelLayoutLoader.LoadPanelsFromXml |
| filesystem/extApps.xml | External desktop tools XML configuration file in SettingsPath | mRemoteNG/App/Info/SettingsFileInfo.cs:19 | filesystem | mRemoteNG/Config/Settings/ExternalAppsSaver.cs::ExternalAppsSaver.Save | mRemoteNG/Config/Settings/ExternalAppsLoader.cs::ExternalAppsLoader.LoadExternalAppsFromXML |
| filesystem/LocalConnectionProperties.xml | Local per-machine connection state (expanded, favorite, connected) paired with shared SQL connections | mRemoteNG/App/Info/SettingsFileInfo.cs:21 | filesystem | mRemoteNG/Config/Connections/SqlConnectionsSaver.cs::SqlConnectionsSaver.UpdateLocalConnectionProperties | mRemoteNG/Config/Connections/SqlConnectionsLoader.cs::SqlConnectionsLoader.ApplyLocalConnectionProperties |
| filesystem/mRemoteNG.log | log4net rolling text log file in %LOCALAPPDATA%/mRemoteNG or portable startup directory | mRemoteNG/App/Logger.cs:159, mRemoteNG/log4net.config | filesystem | mRemoteNG/Messages/MessageWriters/TextLogMessageWriter.cs::TextLogMessageWriter.Write |  |
| filesystem/plugins-directory | <AppBase>/Plugins directory (or PluginFolderPath) scanned for reflection-loaded mRp.*.dll plugins | mRemoteNG/Plugins/PluginService.cs:72 | filesystem |  | mRemoteNG/Plugins/PluginService.cs::PluginService.LoadPlugins, mRemoteNG/Plugins/PluginService.cs::PluginService.GetPluginCatalog |
| filesystem/temp-update-installer | Downloaded update MSI in %TEMP% (or user-selected ZIP path in portable builds) | mRemoteNG/App/Checks/AppUpdater.cs:116 | filesystem | mRemoteNG/App/Checks/AppUpdater.cs::AppUpdater.DownloadUpdateAsync | mRemoteNG/App/Shutdown.cs::Shutdown.RunUpdateFile |
| registry/windows-registry | Windows Registry keys for policy overrides, PuTTY sessions, IE emulation, installer path, and external connector URLs/keys | mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs:19, mRemoteNG/Config/Settings/Registry/RegistryLoader.cs:83, ExternalConnectors/AWS/EC2FetchDataService.cs:82, ExternalConnectors/DSS/SecretServerInterface.cs:33, ExternalConnectors/CPS/PasswordstateInterface.cs:42, ExternalConnectors/VO/VaultOpenbao.cs:14 | filesystem | ExternalConnectors/AWS/EC2FetchDataService.cs::AWSConnectionData.Init, ExternalConnectors/DSS/SecretServerInterface.cs::SSConnectionData.Init, ExternalConnectors/CPS/PasswordstateInterface.cs::CPSConnectionData.Init, ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.GetClient, mRemoteNG/Tools/IeBrowserEmulation.cs::IeBrowserEmulation.Register | mRemoteNG/Config/Settings/Registry/RegistryLoader.cs::RegistryLoader.LoadAllAsync, mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs::PuttySessionsRegistryProvider.GetSessionNames, mRemoteNG/Config/Putty/PuttySessionsRegistryProvider.cs::PuttySessionsRegistryProvider.GetSession, ExternalConnectors/AWS/EC2FetchDataService.cs::AWSConnectionData.Init, ExternalConnectors/DSS/SecretServerInterface.cs::SSConnectionData.Init, ExternalConnectors/CPS/PasswordstateInterface.cs::CPSConnectionData.Init, ExternalConnectors/VO/VaultOpenbao.cs::VaultOpenbao.GetClient |
| ipc/single-instance-mutex | Named Windows Mutex mRemoteNG_SingleInstanceMutex preventing duplicate instances when SingleInstance is enabled | mRemoteNG/App/ProgramRoot.cs:285 | coda | mRemoteNG/App/ProgramRoot.cs::ProgramRoot.StartApplicationAsSingleInstance | mRemoteNG/App/ProgramRoot.cs::ProgramRoot.StartApplicationAsSingleInstance |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
| environment variable skipping Visual C++ Redistributable check at startup | mRemoteNG/App/ProgramRoot.cs:152 | MREMOTENG_SKIP_RUNTIME_CHECKS | mRemoteNG/App/ProgramRoot.cs:152 |
| Windows environment variable locating cmd.exe for Terminal protocol | mRemoteNG/Connection/Protocol/Terminal/Connection.Protocol.Terminal.cs:73 | COMSPEC | mRemoteNG/Connection/Protocol/Terminal/Connection.Protocol.Terminal.cs:73 |
| MSBuild DefineConstants build tags switching portable storage paths and dev options repository | mRemoteNG/mRemoteNG.csproj:40, mRemoteNG/mRemoteNG.csproj:78 | PORTABLE / DEBUG | mRemoteNG/App/ProgramRoot.cs:129, mRemoteNG/App/Startup.cs:51 |
| .NET ApplicationSettingsBase user and application settings (including UpdateAddress https://mremoteng.org/ and SQL/security/theme options) | mRemoteNG/Properties/OptionsUpdatesPage.settings:11, mRemoteNG/Properties/Settings.settings:1 | Options*.settings / Settings.settings | mRemoteNG/Config/Settings/SettingsLoader.cs:48, mRemoteNG/Config/DatabaseConnectors/DatabaseConnectorFactory.cs:13 |
| GitHub Actions secret publishing nightly releases | .github/workflows/Build_mR-NB.yml:398 | GITHUB_TOKEN | .github/workflows/Build_mR-NB.yml:398 |
| GitHub Actions secrets authenticating Reddit release announcements | .github/workflows/post_2_Reddit.yml:13 | REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET / REDDIT_USERNAME / REDDIT_PASSWORD / REDDIT_SUBREDDIT | .github/workflows/post_2_Reddit.yml:21, .github/workflows/post_2_Reddit.yml:28, .github/workflows/post_2_Reddit.yml:41 |
| Legacy AppVeyor/WiX post-build signing and release script variables | mRemoteNGInstaller/Installer/Installer.wixproj:35, Tools/postbuild_installer.ps1:43, Tools/sign_binaries.ps1:41, Tools/github_functions.ps1:11 | APPVEYOR_BUILD_FOLDER / APPVEYOR_PROJECT_NAME / APPVEYOR_BUILD_VERSION / APPVEYOR_REPO_NAME / ACCESS_TOKEN / WEBSITE_TARGET_OWNER / WEBSITE_TARGET_REPOSITORY / WEBSITE_UPDATE_ENABLED / NightlyBuildTagName / cert_path / cert_decrypt_pwd / CertPath / CertPassword | Tools/postbuild_installer.ps1:45, Tools/sign_binaries.ps1:41, Tools/github_functions.ps1:11 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | needs | in_daodan | shell | env | before | whole_system | targets | from_docs | also_in | note | runner | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | mRemoteNG | . | dotnet, tool, install, --global, dotnet-t4 | ci | dichiarato | .github/workflows/Build_mR-NB.yml:120 | dotnet tool install --global dotnet-t4 | Installs the global dotnet-t4 CLI tool required to transform AssemblyInfo.tt. | `{"tools": [{"name": "dotnet", "at": ".github/workflows/Build_mR-NB.yml:79"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | mRemoteNG | . | t4, $ttFile, -P, platformType=${{ matrix.platform }}, -r:"$interopDll" | ci | dichiarato | .github/workflows/Build_mR-NB.yml:130 | t4 $ttFile -P platformType= | Transforms AssemblyInfo.tt into AssemblyInfo.cs with the target platform metadata. | `{"files": [{"name": "mRemoteNG/Properties/AssemblyInfo.tt", "at": ".github/workflows/Build_mR-NB.yml:123"}, {"name": "mRemoteNG/libs/Microsoft.VisualStudio.Interop.dll", "at": ".github/workflows/Build_mR-NB.yml:124"}], "tools": [{"name": "t4", "at": ".github/workflows/Build_mR-NB.yml:120"}]}` | not measured | yes | `{"PLATFORM": "${{ matrix.platform }}"}` | `[{"root": ".", "argv": ["dotnet", "tool", "install", "--global", "dotnet-t4"], "declared_in": ".github/workflows/Build_mR-NB.yml:120"}]` |  |  |  |  |  |  |  |  |
| prepares | mRemoteNG | . | dotnet, restore, $projectPath, -p:Configuration=Release, -p:Platform=${{ matrix.platform }} | ci | dichiarato | .github/workflows/Build_mR-NB.yml:150 | dotnet restore $projectPath -p:Configuration=Release | Restores NuGet packages for the framework-dependent Release configuration of mRemoteNG. | `{"tools": [{"name": "dotnet", "at": ".github/workflows/Build_mR-NB.yml:79"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares | mRemoteNG | . | dotnet, restore, $projectPath, -p:Configuration="Release Self-Contained", -p:Platform=${{ matrix.platform }}, -p:SelfContained=true, -p:RuntimeIdentifier=win-${{ matrix.arch }}, -p:PublishReadyToRun=true | ci | dichiarato | .github/workflows/Build_mR-NB.yml:148 | dotnet restore $projectPath -p:Configuration="Release Self-Contained" | Restores NuGet and runtime packs for the self-contained ReadyToRun Release build of mRemoteNG. | `{"tools": [{"name": "dotnet", "at": ".github/workflows/Build_mR-NB.yml:79"}]}` | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| prepares |  | . | Copy-Item, .\mRemoteNG.PluginContracts\bin\x64\Release\net11.0-windows10.0.26100.0\mRp.Contracts.dll, .\mRemoteNG\bin\x64\Release\Assemblies\ | project | dichiarato | README.plugins.md:30 | mRp.Contracts.dll .\mRemoteNG\bin\x64\Release\Assemblies\ | Copies the shared plugin contracts DLL into Assemblies\ and the four built mRp.*.dll plugin assemblies into Plugins\ (lines 30-34). |  | not measured | yes |  |  | yes | mRemoteNG, mRemoteNG.PluginContracts, mRemoteNG.Plugins.PortScan, mRemoteNG.Plugins.SshTransfer, mRemoteNG.Plugins.AWS, mRemoteNG.Plugins.MultiAddress | yes | README.md:108 | Followed by four Copy-Item commands (README.plugins.md:31-34) copying mRp.PortScan.dll, mRp.SshTransfer.dll, mRp.AWS.dll, and mRp.MultiAddress.dll into mRemoteNG\bin\x64\Release\Plugins\. |  |  |  |
| builds | mRemoteNG | . | &, "$env:MSBUILD_EXE", "$Env:GITHUB_WORKSPACE\mRemoteNG\mRemoteNG.csproj", /p:Configuration="Release", /p:Platform=${{ matrix.platform }}, /p:MSBuildEnableWorkloadResolver=false, /verbosity:minimal | ci | dichiarato | .github/workflows/Build_mR-NB.yml:157 | /p:Configuration="Release" /p:Platform=${{ matrix.platform }} | Builds the framework-dependent Release binary of mRemoteNG on Windows with Visual Studio 2026 MSBuild. | `{"env": [{"name": "MSBUILD_EXE", "at": ".github/workflows/Build_mR-NB.yml:157"}], "tools": [{"name": "dotnet", "at": ".github/workflows/Build_mR-NB.yml:79"}, {"name": "msbuild", "at": ".github/workflows/Build_mR-NB.yml:84"}]}` | not measured | yes |  | `[{"root": ".", "argv": ["t4", "$ttFile", "-P", "platformType=${{ matrix.platform }}", "-r:\"$interopDll\""], "declared_in": ".github/workflows/Build_mR-NB.yml:130"}, {"root": ".", "argv": ["dotnet", "restore", "$projectPath", "-p:Configuration=Release", "-p:Platform=${{ matrix.platform }}"], "declared_in": ".github/workflows/Build_mR-NB.yml:150"}]` |  |  |  |  |  |  |  |  |
| builds | mRemoteNG | . | &, "$env:MSBUILD_EXE", "$Env:GITHUB_WORKSPACE\mRemoteNG\mRemoteNG.csproj", /p:Configuration="Release Self-Contained", /p:Platform=${{ matrix.platform }}, /p:MSBuildEnableWorkloadResolver=false, /verbosity:minimal, /p:SelfContained=true, /p:RuntimeIdentifier=win-${{ matrix.arch }}, /p:PublishDir="$Env:GITHUB_WORKSPACE\mRemoteNG\bin\${{ matrix.platform }}\${{ matrix.arch }}\Release" | ci | dichiarato | .github/workflows/Build_mR-NB.yml:163 | /p:Configuration="Release Self-Contained" | Builds and publishes the self-contained portable Release layout of mRemoteNG for x64 or ARM64. | `{"env": [{"name": "MSBUILD_EXE", "at": ".github/workflows/Build_mR-NB.yml:163"}], "tools": [{"name": "dotnet", "at": ".github/workflows/Build_mR-NB.yml:79"}, {"name": "msbuild", "at": ".github/workflows/Build_mR-NB.yml:84"}]}` | not measured | yes |  | `[{"root": ".", "argv": ["t4", "$ttFile", "-P", "platformType=${{ matrix.platform }}", "-r:\"$interopDll\""], "declared_in": ".github/workflows/Build_mR-NB.yml:130"}, {"root": ".", "argv": ["dotnet", "restore", "$projectPath", "-p:Configuration=\"Release Self-Contained\"", "-p:Platform=${{ matrix.platform }}", "-p:SelfContained=true", "-p:RuntimeIdentifier=win-${{ matrix.arch }}", "-p:PublishReadyToRun=true"], "declared_in": ".github/workflows/Build_mR-NB.yml:148"}]` |  |  |  |  |  |  |  |  |
| builds |  | . | &, "$env:ProgramFiles(x86)\Microsoft Visual Studio\2026\Enterprise\MSBuild\Current\Bin\MSBuild.exe", mRemoteNG.sln, /p:Configuration=Debug, /p:Platform=x64 | project | dichiarato | README.md:88 | MSBuild.exe" mRemoteNG.sln /p:Configuration=Debug /p:Platform=x64 | Builds the main mRemoteNG.sln solution (app, ExternalConnectors, PluginContracts, ObjectListView, tests, CustomActions, Installer) locally on Windows. | `{"tools": [{"name": "Visual Studio 2026 MSBuild", "at": "README.md:81"}, {"name": "dotnet 11 SDK", "at": "README.md:81"}]}` | not measured | yes |  |  | yes |  | yes |  |  |  |  |  |
| builds |  | . | dotnet, build, mRemoteNG.Plugins.sln, -c, Release, -p:Platform=x64 | project | dichiarato | README.md:100 | dotnet build mRemoteNG.Plugins.sln -c Release -p:Platform=x64 | Builds the plugin contracts, all four runtime plugins, and both plugin test projects from mRemoteNG.Plugins.sln. | `{"tools": [{"name": "dotnet", "at": "README.md:81"}]}` | not measured |  |  |  | yes |  | yes |  |  |  |  |  |
| builds |  | . | &, "$env:ProgramFiles(x86)\Microsoft Visual Studio\2026\Enterprise\MSBuild\Current\Bin\MSBuild.exe", mRemoteNG.Plugins.sln, /p:Configuration=Release, /p:Platform=x64 | project | dichiarato | README.plugins.md:10 | MSBuild.exe" mRemoteNG.Plugins.sln /p:Configuration=Release /p:Platform=x64 | Builds mRemoteNG.Plugins.sln with Visual Studio 2026 MSBuild on Windows. | `{"tools": [{"name": "Visual Studio 2026 MSBuild", "at": "README.plugins.md:7"}]}` | not measured | yes |  |  | yes |  | yes |  |  |  |  |  |
| builds | Installer | mRemoteNGInstaller/Installer | powershell.exe, -ExecutionPolicy, Bypass, -File, $(InstallerSolutionDir)Tools\postbuild_installer.ps1, -SolutionDir, $(InstallerSolutionDir)\\, -TargetDir, $(TargetDir), -TargetFileName, mRemoteNG.exe, -ConfigurationName, $(Configuration), -CertificatePath, $(CertPath), -CertificatePassword, $(CertPassword), -ExcludeFromSigning, PuTTYNG.exe | project | dichiarato | mRemoteNGInstaller/Installer/Installer.wixproj:36 | Tools\postbuild_installer.ps1 | Post-build MSBuild Exec step signing binaries and finalizing the WiX MSI installer output. |  | not measured | yes |  |  |  |  |  |  | Guarded by Condition="'$(APPVEYOR_BUILD_FOLDER)' != ''" (Installer.wixproj:35), so it only runs under AppVeyor; requires optional MSBuild signing properties $(CertPath) and $(CertPassword). |  |  |  |
| builds | Installer | . | msbuild, mRemoteNGInstaller/Installer/Installer.wixproj, /p:Configuration=Release, /p:Platform=x64 | convention | dichiarato | mRemoteNGInstaller/Installer/Installer.wixproj:1 | WixToolset.Sdk/7.0.0 | Builds the WiX Toolset v7 MSI installer package from Installer.wixproj. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ExternalConnectors | . | dotnet, build, ExternalConnectors/ExternalConnectors.csproj, -p:Platform=x64 | convention | dichiarato | ExternalConnectors/ExternalConnectors.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the ExternalConnectors class library. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mRemoteNG.PluginContracts | . | dotnet, build, mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.PluginContracts/mRemoteNG.PluginContracts.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the shared plugin contracts assembly (mRp.Contracts.dll). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | ObjectListView.NetCore | . | dotnet, build, ObjectListView/ObjectListView.NetCore.csproj | convention | dichiarato | ObjectListView/ObjectListView.NetCore.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the vendored ObjectListView WinForms control library. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | CustomActions | . | msbuild, mRemoteNGInstaller/CustomActions/CustomActions.csproj, /p:Platform=x64 | convention | dichiarato | mRemoteNGInstaller/CustomActions/CustomActions.csproj:3 | <TargetFramework>net481</TargetFramework> | Builds the .NET Framework 4.8.1 WiX DTF CustomActions library. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mRemoteNG.Plugins.PortScan | . | dotnet, build, mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.PortScan/mRemoteNG.Plugins.PortScan.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the Port Scan plugin assembly (mRp.PortScan.dll). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mRemoteNG.Plugins.AWS | . | dotnet, build, mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.AWS/mRemoteNG.Plugins.AWS.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the AWS EC2 plugin assembly (mRp.AWS.dll). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mRemoteNG.Plugins.SshTransfer | . | dotnet, build, mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.SshTransfer/mRemoteNG.Plugins.SshTransfer.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the SSH File Transfer plugin assembly (mRp.SshTransfer.dll). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | mRemoteNG.Plugins.MultiAddress | . | dotnet, build, mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.MultiAddress/mRemoteNG.Plugins.MultiAddress.csproj:1 | <Project Sdk="Microsoft.NET.Sdk"> | Builds the Multi-Address plugin assembly (mRp.MultiAddress.dll). |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | mRemoteNGTests | . | dotnet, test, mRemoteNGTests/mRemoteNGTests.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNGTests/mRemoteNGTests.csproj:26 | <PackageReference Include="NUnit" /> | Runs the main NUnit unit and integration test suite (187 test files, 1,585 test/case attributes) against mRemoteNG. |  | not measured |  |  |  |  |  |  |  | Requires mRemoteNG to be built first with Visual Studio MSBuild so Interop.MSTSCLib.dll exists in mRemoteNG/bin/x64/$(Configuration)/. | dotnet test (NUnit) | unit | mRemoteNGTests/App/ProgramRootTests.cs:9 |
| tests | mRemoteNGSpecs | . | dotnet, test, mRemoteNGSpecs/mRemoteNGSpecs.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNGSpecs/mRemoteNGSpecs.csproj:22 | <PackageReference Include="SpecFlow.NUnit" /> | Runs the 5 SpecFlow/NUnit BDD scenarios for CredentialRepository and CredentialRepositoryList. |  | not measured |  |  |  |  |  |  |  | Not included in mRemoteNG.sln or mRemoteNG.Plugins.sln; must be invoked directly by project path. | dotnet test (SpecFlow.NUnit) | integration | mRemoteNGSpecs/Features/CredentialRepository.feature:1 |
| tests | mRemoteNG.Plugins.PortScan.Tests | . | dotnet, test, mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.PortScan.Tests/mRemoteNG.Plugins.PortScan.Tests.csproj:15 | <PackageReference Include="NUnit" /> | Runs the NUnit test suite (4 test files, 52 test/case attributes) for the Port Scan plugin. |  | not measured |  |  |  |  |  |  |  |  | dotnet test (NUnit) | unit | mRemoteNG.Plugins.PortScan.Tests/PortScanServiceTests.cs:11 |
| tests | mRemoteNG.Plugins.MultiAddress.Tests | . | dotnet, test, mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj, -p:Platform=x64 | convention | dichiarato | mRemoteNG.Plugins.MultiAddress.Tests/mRemoteNG.Plugins.MultiAddress.Tests.csproj:16 | <PackageReference Include="NUnit" /> | Runs the NUnit test suite (1 test file, 17 test attributes) for the Multi-Address plugin. |  | not measured |  |  |  |  |  |  |  |  | dotnet test (NUnit) | unit | mRemoteNG.Plugins.MultiAddress.Tests/MultiAddressPluginTests.cs:14 |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | before | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | mRemoteNG | Main Workspace | . | mRemoteNG/bin/x64/Debug/mRemoteNG.exe, --skip-runtime-checks | proposal | proposto | Starts the mRemoteNG Windows desktop application and opens the main DockPanelSuite workspace. | mRemoteNG is a Windows WinExe whose Debug\|x64 build writes mRemoteNG/bin/x64/Debug/mRemoteNG.exe; --skip-runtime-checks bypasses the VC++ Redistributable check on dev hosts. | windows | `[{"root": ".", "argv": ["msbuild", "mRemoteNG.sln", "/p:Configuration=Debug", "/p:Platform=x64"], "declared_in": "README.md:88"}]` | mRemoteNG/mRemoteNG.csproj:10, mRemoteNG/mRemoteNG.csproj:43, mRemoteNG/App/ProgramRoot.cs:38, mRemoteNG/App/ProgramRoot.cs:146 | Also hosts the docked Connection Tree Window, Connection Sessions Panel, Connection Config Panel, Options Window, Active Directory Import Window, External Tools Window, Update Window, Notifications and Error Window, and Export and Password Dialogs. | not measured |  |
| starts |  |  | . | mRemoteNG/bin/x64/Release/mRemoteNG.exe, --skip-runtime-checks | proposal | proposto | Builds the app and plugins, stages plugin assemblies into Plugins\, and launches mRemoteNG with all plugins enabled. | Running mRemoteNG with its four dynamically loaded plugins requires building both solutions and staging mRp.Contracts.dll into Assemblies\ and mRp.*.dll into Plugins\ before starting mRemoteNG.exe. | windows | `[{"root": ".", "argv": ["msbuild", "mRemoteNG.sln", "/p:Configuration=Release", "/p:Platform=x64"], "declared_in": "README.md:88"}, {"root": ".", "argv": ["dotnet", "build", "mRemoteNG.Plugins.sln", "-c", "Release", "-p:Platform=x64"], "declared_in": "README.md:100"}, {"root": ".", "argv": ["Copy-Item", ".\\mRemoteNG.PluginContracts\\bin\\x64\\Release\\net11.0-windows10.0.26100.0\\mRp.Contracts.dll", ".\\mRemoteNG\\bin\\x64\\Release\\Assemblies\\"], "declared_in": "README.plugins.md:30"}]` | mRemoteNG/mRemoteNG.csproj:60, mRemoteNG/Plugins/PluginService.cs:72, README.plugins.md:30, mRemoteNG/App/ProgramRoot.cs:146 |  | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MREMOTENG_SKIP_RUNTIME_CHECKS | When set to 1 or true, skips the startup check for installed Visual C++ Redistributable x64 runtimes. | no | mRemoteNG, mRemoteNGTests | starts, tests | mRemoteNG/App/ProgramRoot.cs:152, mRemoteNGTests/App/ProgramRootTests.cs:16 | no | bypass startup Visual C++ Redistributable runtime check |  |  |
| COMSPEC | Windows shell executable path; defaults to C:\Windows\System32\cmd.exe when unset. | no | mRemoteNG, mRemoteNGTests | starts, tests | mRemoteNG/Connection/Protocol/Terminal/Connection.Protocol.Terminal.cs:73, mRemoteNGTests/Tools/ExternalToolsArgumentParserTests.cs:99 | no | fallback Windows command interpreter for Terminal connections and argument expansion tests | mRemoteNG/Connection/Protocol/Terminal/Connection.Protocol.Terminal.cs:73 |  |
| PATH | OS executable search path inspected to find AnyDesk, Windows Terminal, and dotnet-t4. | no | mRemoteNG | starts, builds | mRemoteNG/Connection/Protocol/AnyDesk/ProtocolAnyDesk.cs:187, mRemoteNG/Connection/Protocol/Terminal/Connection.Protocol.Terminal.cs:214, .github/workflows/Build_mR-NB.yml:122 | no | locating AnyDesk, Windows Terminal, op.exe, and dotnet global tools |  | `[{"where": "ci", "at": ".github/workflows/Build_mR-NB.yml:122", "how": "reference"}]` |
| PLATFORM | Target build architecture (x64 or ARM64) read as fallback by AssemblyInfo.ttinclude and passed into the CI dotnet-t4 transform step. | no | mRemoteNG | prepares | mRemoteNG/Properties/AssemblyInfo.ttinclude:42 | no | T4 AssemblyInfo platform metadata fallback during CI build | mRemoteNG/Properties/AssemblyInfo.ttinclude:43 | `[{"where": "ci", "at": ".github/workflows/Build_mR-NB.yml:132", "how": "variable"}]` |
| MSBUILD_EXE | Resolved path to Visual Studio 2026 MSBuild.exe exported by the CI setup step. | no | mRemoteNG | builds | .github/workflows/Build_mR-NB.yml:157, .github/workflows/Build_mR-NB.yml:163 | no | CI-resolved Visual Studio MSBuild path exported by step (03b) of Build_mR-NB.yml |  | `[{"where": "ci", "at": ".github/workflows/Build_mR-NB.yml:110", "how": "variable"}]` |
| APPVEYOR_BUILD_FOLDER | AppVeyor build directory variable gating Installer.wixproj post-build signing and release scripts. | no | Installer | builds, release | mRemoteNGInstaller/Installer/Installer.wixproj:35, Tools/postbuild_installer.ps1:43 | no | enables AppVeyor post-build signing and release upload scripts |  |  |
| cert_decrypt_pwd | Secret password passed to appveyor-tools secure-file to decrypt the code-signing certificate. | yes | Installer | release | Tools/sign_binaries.ps1:41 | no | decrypts the encrypted code-signing certificate file on AppVeyor |  |  |
| GITHUB_TOKEN | GitHub Actions token authorizing creation of nightly releases and upload of ZIP assets. | yes | mRemoteNG | release | .github/workflows/Build_mR-NB.yml:398 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/Build_mR-NB.yml:398", "how": "secret"}]` |
| ACCESS_TOKEN | Personal access token used by Tools/github_functions.ps1 when publishing releases via PowerShell. | yes | mRemoteNG | release | Tools/github_functions.ps1:11 | yes |  |  |  |
| CLIENT_ID | Reddit OAuth2 application client ID used by post_2_Reddit.yml. | yes |  | release | .github/workflows/post_2_Reddit.yml:21 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/post_2_Reddit.yml:13", "how": "secret"}]` |
| CLIENT_SECRET | Reddit OAuth2 application client secret used by post_2_Reddit.yml. | yes |  | release | .github/workflows/post_2_Reddit.yml:21 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/post_2_Reddit.yml:14", "how": "secret"}]` |
| USERNAME | Reddit account username used by post_2_Reddit.yml. | no |  | release | .github/workflows/post_2_Reddit.yml:27 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/post_2_Reddit.yml:15", "how": "secret"}]` |
| PASSWORD | Reddit account password used for OAuth2 password grant in post_2_Reddit.yml. | yes |  | release | .github/workflows/post_2_Reddit.yml:28 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/post_2_Reddit.yml:16", "how": "secret"}]` |
| SUBREDDIT | Target subreddit name posted to by post_2_Reddit.yml. | no |  | release | .github/workflows/post_2_Reddit.yml:41 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/post_2_Reddit.yml:17", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mRemoteNG | Export and Password Dialogs | form | MiscTools.PasswordDialog("Profile password", true) | Opt-in local RBAC user profile password prompt (enabled via UseUserProfiles); first run initializes the built-in Admin and current Windows user with the entered password. | mRemoteNG/App/Runtime.cs:87 | mRemoteNG/Config/UserProfiles/SqliteUserProfileStore.cs:110 | `{"from": "seed", "at": "mRemoteNG/App/Runtime.cs:104", "user": "Admin"}` | Local user profile authentication and encrypted SQLite profile loading |  |
|  | Main Workspace | form | f.ShowDialog(); | Interactive WinForms dialog prompting for Delinea Secret Server URL, username, password, optional OTP, or Windows SSO. | ExternalConnectors/DSS/SecretServerInterface.cs:57 |  | `{"from": "external"}` | Fetch remote session credentials from external password vaults | Delinea Secret Server |
|  | Main Workspace | api key | f.ShowDialog(); | Interactive WinForms dialog prompting for Passwordstate URL, API key (or Windows SSO), and optional OTP. | ExternalConnectors/CPS/PasswordstateInterface.cs:66 |  | `{"from": "external"}` | Fetch remote session credentials from external password vaults | Passwordstate |
|  | Main Workspace | token | voForm.ShowDialog(); | Interactive WinForms dialog prompting for HashiCorp Vault / OpenBao URL and bearer token. | ExternalConnectors/VO/VaultOpenbao.cs:21 |  | `{"from": "external"}` | Fetch remote session credentials from external password vaults | Vault / OpenBao |
|  | Main Workspace | api key | f.ShowDialog(); | Interactive WinForms dialog prompting for AWS Access Key ID and Secret Access Key for EC2 instance IP lookup. | ExternalConnectors/AWS/EC2FetchDataService.cs:99 |  | `{"from": "external"}` | Open remote connection with plugin address resolution and protocol session | AWS Compute (EC2) |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| ObjectListView/ (vendored third-party UI control library) | Vendored third-party GPL-3 ObjectListView control compiled as a project in mRemoteNG.sln and consumed by ConnectionTree; not modeled as a first-party system component. |
| mRemoteNGTests/, mRemoteNGSpecs/, mRemoteNG.Plugins.PortScan.Tests/, mRemoteNG.Plugins.MultiAddress.Tests/ | Automated NUnit and SpecFlow test projects; omitted from runtime system nodes. |
| mRemoteNGDocumentation/ and Add-ons/ | Sphinx documentation source tree (built on Read The Docs) and add-on documentation/links; documentation only. |
| Tools/ and .github/ | Build, code-signing, legacy AppVeyor release scripts, vendored Microsoft build binaries (Tools/exes/), and GitHub Actions workflows; development/release tooling rather than runtime application components. |
| UltraVNC SingleClick panel (mRemoteNG/UI/Window/UltraVNCWindow.cs) and XML Credential Manager (Runtime.UseCredentialManager) | UltraVNCWindow has its ActiveX VNC listener commented out and menu item hidden; Runtime.UseCredentialManager is hardcoded to false, so neither runs active user flows in this commit. |
| ODBC database connector (mRemoteNG/Config/DatabaseConnectors/OdbcDatabaseConnector.cs) | Present in source, but DatabaseConnectorFactory.DatabaseConnector throws NotSupportedException for 'odbc', so it is not wired as an active runtime database backend. |

### Of the graph

| what | class |
| --- | --- |
| mRemoteNG is a native Windows Forms/WPF desktop application and exposes no HTTP server routes; graph.routes is empty and entry_points uses desktop-specific kinds (main, window, plugin, action, scheduled, event, custom_action, workflow, test). | no_http_server |
| 15 OptionsPage controls under mRemoteNG/UI/Forms/OptionsPages/, secondary dialogs (FrmAbout, FrmInputBox, frmTaskDialog), and menu items across SessionsMenu/ViewMenu/HelpMenu/ConnectionContextMenu are not individually enumerated in entry_points.action. | unenumerated_ui_dialogs |
| 188 test files in mRemoteNGTests/, 2 SpecFlow features in mRemoteNGSpecs/, and 4 test files in mRemoteNG.Plugins.PortScan.Tests/ are summarized by representative entries rather than enumerating every test fixture. | unenumerated_tests |
| Plugin assemblies (mRp.PortScan.dll, mRp.SshTransfer.dll, mRp.AWS.dll, mRp.MultiAddress.dll) are built in a separate solution (mRemoteNG.Plugins.sln) and loaded dynamically via AssemblyLoadContext reflection from Plugins/; there is no compile-time ProjectReference from mRemoteNG to any plugin project. | runtime_plugin_loading |
| UltraVNCWindow (mRemoteNG/UI/Window/UltraVNCWindow.cs) has its ActiveX VNC listener commented out and menu entry hidden, Runtime.UseCredentialManager is hardcoded to false, and OdbcDatabaseConnector is blocked with NotSupportedException in DatabaseConnectorFactory. | disabled_or_unwired_features |
| ExternalConnectors.AWS writes AWS access key ID and secret key to HKCU\SOFTWARE\mRemoteAWSInterface in the Windows Registry at runtime (ExternalConnectors/AWS/EC2FetchDataService.cs:111-112). | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| ExternalConnectors | ExternalConnectors is a class library | OutputType is Library (ExternalConnectors/ExternalConnectors.csproj:6) loaded in-process by mRemoteNG and mRemoteNG.Plugins.AWS. | not_started |
| mRemoteNG.PluginContracts | mRemoteNG.PluginContracts is a shared contract library | Builds mRp.Contracts.dll defining plugin interfaces; it has no standalone executable entry point. | not_started |
| ObjectListView.NetCore | ObjectListView.NetCore is a vendored WinForms control library | Builds ObjectListView.dll referenced by mRemoteNG; it is not started standalone. | not_started |
| mRemoteNGTests | mRemoteNGTests is a test library | Executed via dotnet test / NUnit, not started as a service or app. | not_started |
| mRemoteNGSpecs | mRemoteNGSpecs is a SpecFlow test library | Executed via dotnet test / SpecFlow.NUnit, not started standalone. | not_started |
| CustomActions | CustomActions is a WiX DTF MSI custom action library | Invoked by Windows Installer during MSI execution, not started directly. | not_started |
| Installer | Installer builds an MSI installer package | WiX Toolset v7 project producing an MSI installed via msiexec, not a running app process. | not_started |
| mRemoteNG.Plugins.PortScan | mRemoteNG.Plugins.PortScan is a dynamically loaded plugin library | Loaded from Plugins/mRp.PortScan.dll by mRemoteNG at runtime; cannot start standalone. | not_started |
| mRemoteNG.Plugins.AWS | mRemoteNG.Plugins.AWS is a dynamically loaded plugin library | Loaded from Plugins/mRp.AWS.dll by mRemoteNG at runtime; cannot start standalone. | not_started |
| mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.SshTransfer is a dynamically loaded plugin library | Loaded from Plugins/mRp.SshTransfer.dll by mRemoteNG at runtime; cannot start standalone. | not_started |
| mRemoteNG.Plugins.MultiAddress | mRemoteNG.Plugins.MultiAddress is a dynamically loaded plugin library | Loaded from Plugins/mRp.MultiAddress.dll by mRemoteNG at runtime; cannot start standalone. | not_started |
| mRemoteNG.Plugins.PortScan.Tests | mRemoteNG.Plugins.PortScan.Tests is a test library | Executed via dotnet test / NUnit, not started standalone. | not_started |
| mRemoteNG.Plugins.MultiAddress.Tests | mRemoteNG.Plugins.MultiAddress.Tests is a test library | Executed via dotnet test / NUnit, not started standalone. | not_started |
| ExternalConnectors | No dedicated test project for ExternalConnectors | Only a single test file under mRemoteNGTests/ExternalConnectors/ exists; ExternalConnectors has no standalone test runner. | no_tests |
| mRemoteNG.PluginContracts | No tests for mRemoteNG.PluginContracts | Contains only interfaces and DTOs exercised indirectly by plugin test suites. | no_tests |
| ObjectListView.NetCore | No tests for vendored ObjectListView.NetCore | Third-party vendored WinForms control library without tests in this repository. | no_tests |
| CustomActions | No tests for WiX CustomActions | No test project references mRemoteNGInstaller/CustomActions/CustomActions.csproj. | no_tests |
| Installer | No automated tests for WiX Installer | No MSI installation test suite exists in the repository. | no_tests |
| mRemoteNG.Plugins.AWS | No test project for mRemoteNG.Plugins.AWS | mRemoteNG.Plugins.sln includes test projects for PortScan and MultiAddress, but none for AWS. | no_tests |
| mRemoteNG.Plugins.SshTransfer | No test project for mRemoteNG.Plugins.SshTransfer | mRemoteNG.Plugins.sln includes test projects for PortScan and MultiAddress, but none for SshTransfer. | no_tests |
| mRemoteNG | No automated end-to-end UI tests for mRemoteNG desktop screens | mRemoteNGTests runs NUnit unit/form-component tests (with vendored nUnitForms helpers) but no automated desktop UI driver drives the running WinForms/WPF application. | no_ui_tests |
| mRemoteNG | No declared CLI or VS Code debug launch configuration | The repository contains no .vscode/launch.json or Properties/launchSettings.json; developers debug mRemoteNG.sln inside Visual Studio 2026. | no_debug |
| ExternalConnectors | External vault, AWS, SQL, and Active Directory flows require external accounts | Delinea Secret Server, Passwordstate, 1Password CLI, HashiCorp Vault/OpenBao, AWS EC2, SQL Server/MySQL/ODBC, and Active Directory require real third-party/enterprise servers and credentials not present in the repo. | external_account_required |
| mRemoteNG | Release, signing, packaging, changelog, issue moderation, and Reddit workflows/scripts outside the five kinds | Declared in .github/workflows/Build_mR-NB.yml (ZIP + GitHub Release), add_PR_2_chlog.yml (CHANGELOG update), filter-links.yml (issue comment sanitization), post_2_Reddit.yml (Reddit announcement), and Tools/*.ps1 / Tools/encrypt.bat / Tools/decrypt.bat (binary signing, LargeAddressAware, GitHub upload, update manifest generation). | other_kind |
