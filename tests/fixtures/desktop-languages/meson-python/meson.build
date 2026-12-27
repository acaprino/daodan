project('shop', version: '1.0.0')

gnome = import('gnome')
python = import('python').find_installation('python3')
folder = get_option('prefix') / get_option('datadir') / 'shop'

gnome.compile_resources('shop', 'data/shop.gresource.xml', source_dir: 'data', gresource_bundle: true,
                        install: true, install_dir: folder)
install_data('src/till.py', install_dir: folder / 'shop')
configure_file(input: 'src/shop-till.in', output: 'shop-till',
               configuration: {'PYTHON': python.full_path(), 'folder': folder},
               install: true, install_dir: get_option('bindir'), install_mode: 'rwxr-xr-x')
install_data('src/stock-top', install_dir: get_option('bindir'), install_mode: 'rwxr-xr-x')
install_data('data/com.example.till.desktop', install_dir: get_option('datadir') / 'applications')
install_data('data/com.example.till.gschema.xml', install_dir: get_option('datadir') / 'glib-2.0' / 'schemas')
gnome.post_install(glib_compile_schemas: true, gtk_update_icon_cache: true, update_desktop_database: true)
