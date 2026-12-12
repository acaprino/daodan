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
