project('shop', 'c', version: '1.0.0')

programs = get_option('bindir')
python = import('python').find_installation('python3')

# Till: a Python program with a window, written by the configure
configure_file(input: 'shop-till.in', output: 'shop-till', configuration: {'python': python.full_path()},
               install: true, install_dir: programs, install_mode: 'rwxr-xr-x')
# Stock: a JavaScript program with a window, a link among the programs to a file of the project's own folder
install_data('stock.js', install_dir: get_option('datadir') / 'shop', rename: 'shop-stock', install_mode: 'rwxr-xr-x')
install_symlink('shop-stock', install_dir: programs, pointing_to: '..' / get_option('datadir') / 'shop' / 'shop-stock')
# a script no entry opens, one that writes in a terminal, and a daemon outside the programs
install_data('shop-export', 'shop-report', install_dir: programs, install_mode: 'rwxr-xr-x')
install_data('shop-watch', install_dir: get_option('libexecdir'), install_mode: 'rwxr-xr-x')
# a compiled program with a window, which its target already starts
executable('shop-scale', 'scale.c', install: true)

install_subdir('data', install_dir: get_option('datadir') / 'applications', strip_directory: true)
