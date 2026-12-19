"""Shop-wide settings shared by the server, the jobs and the transfer tools."""

from shop_config.settings import Settings, SettingsError, load_settings

__all__ = ["Settings", "SettingsError", "load_settings"]
