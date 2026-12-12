"""Only syntax supported by the manifest grammar contributes a static declaration."""

from daodan.core import build_units


def test_gemfile_binds_multiline_arguments_to_the_call():
    unit, = build_units._gemfile(None, "app/Gemfile", """
# gem 'comment', path: 'wrong'
other.gem 'wrong'
gem('local',
    path: 'lib')
gem "http", ">= 1", # lower bound
            "< 2"
gem computed_name
""")
    assert unit["dependencies"] == ["http", "local"]
    assert unit["versions"] == {"http": ">= 1, < 2"}
    assert unit["path_dependencies"] == [{"name": "local", "path": "app/lib"}]
    gap, = unit["gaps"]
    assert "name" in gap["detail"] and gap["remedy"]


def test_gemspec_uses_the_block_parameter_and_skips_interpolated_requirements():
    unit, = build_units._gemspec(None, "example.gemspec", """
Gem::Specification.new do |spec|
  other.name = 'wrong'
  spec.name = "example"
  # spec.add_dependency 'comment'
  other.add_dependency 'unrelated'
  spec.add_runtime_dependency("wire", "~> 2")
  spec.add_development_dependency 'test', ">= #{version}"
end
""")
    assert unit["name"] == "example"
    assert unit["dependencies"] == ["test", "wire"]
    assert unit["versions"] == {"wire": "~> 2"}
    gap, = unit["gaps"]
    assert "requirement for test" in gap["detail"] and gap["remedy"]


def test_swiftpm_binds_only_the_package_dependencies_and_distinguishes_branches():
    unit, = build_units._package_swift(None, "app/Package.swift", """
// let fake = Package(name: "Ignore")
let package = Package(
    name: "Main",
    dependencies: [
        // .package(path: "comment"),
        .package(path: "Modules/Library"),
        .package(url: "https://example.test/one.git", from: "1.2.3"),
        .package(url: "https://example.test/two.git", branch: "main"),
        .package(url: "https://example.test/three.git", .exact("3.0.0")),
        .package(url: location, from: "4.0.0")
    ]
)
""")
    assert unit["name"] == "Main"
    assert unit["dependencies"] == ["one", "three", "two"]
    assert unit["versions"] == {"one": 'from: "1.2.3"', "three": '.exact("3.0.0")'}
    assert unit["path_dependencies"] == [{"name": "Library", "path": "app/Modules/Library"}]
    gap, = unit["gaps"]
    assert "URL" in gap["detail"] and gap["remedy"]


def test_swiftpm_toolchain_rejects_a_malformed_version_with_a_valid_prefix():
    from types import SimpleNamespace
    from daodan.core.premap import project_files

    inventory = SimpleNamespace(files=["Package.swift"], text=lambda rel: "// swift-tools-version:5.9oops\n")
    record = project_files.run(SimpleNamespace(inventory=inventory))
    assert "toolchains" not in record["facts"]
    gap, = record["gaps"]
    assert "swift-tools-version" in gap["detail"] and gap["remedy"]


def test_mix_limits_tuples_and_keyword_options_to_project_dependencies():
    unit, = build_units._mix(None, "apps/shop/mix.exs", """
defmodule Shop.MixProject do
  # app: :comment, apps_path: "comment"
  def project do
    [app: :shop, deps: packages(), aliases: [{:unrelated, "~> 8"}]]
  end
  defp packages, do: [
    {:http, "~> 1.0", only: :test},
    {:core, in_umbrella: true},
    {:local, path: "../local"},
    {:other, path: System.get_env("OTHER")}
  ]
end
""")
    assert unit["name"] == "shop" and unit["kind"] == "mix-project"
    assert unit["dependencies"] == ["http"]
    assert unit["versions"] == {"http": "~> 1.0"}
    assert unit["path_dependencies"] == [{"name": "core", "path": None}, {"name": "local", "path": "apps/local"}]
    gap, = unit["gaps"]
    assert "path" in gap["detail"] and "other" in gap["detail"] and gap["remedy"]


def test_terraform_reads_the_direct_source_after_nested_objects():
    unit, = build_units._terraform(None, "main.tf", """
# module "comment" { source = "./wrong" }
module "network" {
  settings = { source = "./nested" }
  source = "./modules/network"
}
module "registry" { source = "example/network/aws" }
module "dynamic" { source = "./${var.module_path}" }
""")
    assert unit["members"] == ["./modules/network"]
    assert unit["path_dependencies"] == [{"name": "network", "path": "modules/network"}]
    gap, = unit["gaps"]
    assert "source" in gap["detail"] and gap["remedy"]
    assert build_units._terraform(None, "main.tf", 'resource "example" "service" {}') == []


def test_zon_paths_belong_to_dependencies_and_quoted_identifiers_are_names():
    unit, = build_units._zig(None, "build.zig.zon", """
.{
    // .name = .comment,
    .name = .main,
    .other = .{ .path = "unrelated" },
    .dependencies = .{
        .@"local-library" = .{ .path = "lib" },
        .remote = .{ .url = "https://example.test/lib.tar.gz" },
    },
}
""")
    assert unit["name"] == "main"
    assert unit["path_dependencies"] == [{"name": "local-library", "path": "lib"}]


def test_zon_does_not_take_a_nested_name_for_the_package():
    unit, = build_units._zig(None, "build.zig.zon", '.{ .other = .{ .name = "nested" } }')
    assert unit["name"] is None
    gap, = unit["gaps"]
    assert "package name" in gap["detail"] and gap["remedy"]


def test_cabal_registration_does_not_infer_package_names_or_dependencies():
    unit, = build_units._cabal(None, "lib/different.cabal", "name: example\nlibrary\n  build-depends: base\n")
    assert unit["directory"] == "lib" and unit["name"] is None and not unit["dependencies"]
    gap, = unit["gaps"]
    assert gap["kind"] == "manifest_partial" and "Cabal" in gap["detail"] and "build-depends" in gap["remedy"]


def test_dune_registration_leaves_the_project_name_unknown():
    unit, = build_units._dune(None, "ml/dune-project", "(lang dune 3.0)\n(package (name other))\n(name project)\n")
    assert unit["directory"] == "ml" and unit["name"] is None
    gap, = unit["gaps"]
    assert gap["kind"] == "manifest_partial" and "Dune" in gap["detail"] and "top-level name" in gap["remedy"]
