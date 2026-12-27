project('shop', version: '1.0.0')

gnome = import('gnome')
gjs = dependency('gjs-1.0').get_variable(pkgconfig: 'gjs_console')
folder = get_option('prefix') / get_option('datadir') / 'shop'

gnome.compile_resources('shop', 'data/shop.gresource.xml', source_dir: ['data', 'src'], gresource_bundle: true,
                        install: true, install_dir: folder)
configure_file(input: 'src/com.example.till.in', output: 'com.example.till',
               configuration: {'GJS': gjs, 'folder': folder},
               install: true, install_dir: folder, install_mode: 'rwxr-xr-x')
install_symlink('shop-till', install_dir: get_option('bindir'), pointing_to: folder / 'com.example.till')
install_data('src/stock-top', install_dir: get_option('bindir'), install_mode: 'rwxr-xr-x')
install_data('data/com.example.till.desktop', install_dir: get_option('datadir') / 'applications')
install_data('data/com.example.till.gschema.xml', install_dir: get_option('datadir') / 'glib-2.0' / 'schemas')
gnome.post_install(glib_compile_schemas: true, gtk_update_icon_cache: true, update_desktop_database: true)
