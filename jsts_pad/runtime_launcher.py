# JSTS Pad
# Copyright (C) 2026 Bruno Machado
# SPDX-License-Identifier: GPL-3.0-or-later
"""Launch host files, folders, editors and web resources safely."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath
from urllib.parse import urlparse

from PyQt6.QtCore import QObject, QProcess, QProcessEnvironment, pyqtSignal

from jsts_pad.file_io import absolute_user_path
from jsts_pad.runtime_paths import RuntimePaths


EDITOR_OVERRIDE_VARIABLE = "JSTS_PAD_EDITOR"

_SANITIZED_VARIABLES = frozenset(
    {
        "APPDIR",
        "APPIMAGE",
        "ARGV0",
        "OWD",
        "LD_LIBRARY_PATH",
        "PYTHONHOME",
        "PYTHONPATH",
        "PYTHONEXECUTABLE",
        "QT_PLUGIN_PATH",
        "QT_QPA_PLATFORM_PLUGIN_PATH",
        "QML2_IMPORT_PATH",
        "QML_IMPORT_PATH",
    }
)


@dataclass(frozen=True, slots=True)
class LaunchCommand:
    program: str
    arguments: tuple[str, ...] = ()
    working_directory: Path | None = None


class RuntimeLauncher(QObject):
    """Open host-side applications without leaking bundled runtime paths."""

    status_message = pyqtSignal(str)
    launch_error = pyqtSignal(str)

    def __init__(self, runtime_paths: RuntimePaths, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.runtime_paths = runtime_paths

    def _host_environment_mapping(self) -> dict[str, str]:
        environment = dict(os.environ)
        if self.runtime_paths.running_as_appimage or self.runtime_paths.running_frozen:
            for name in _SANITIZED_VARIABLES:
                environment.pop(name, None)
            host_path = self._host_path()
            if host_path:
                environment["PATH"] = host_path
            for name in ("LD_LIBRARY_PATH", "PYTHONHOME", "PYTHONPATH"):
                original_name = f"APPIMAGE_ORIGINAL_{name}"
                original_value = os.environ.get(original_name)
                if original_value is not None:
                    environment[name] = original_value
                environment.pop(original_name, None)
        return environment

    def process_environment(self) -> QProcessEnvironment:
        environment = QProcessEnvironment.systemEnvironment()
        if not self.runtime_paths.running_as_appimage and not self.runtime_paths.running_frozen:
            return environment
        for name in _SANITIZED_VARIABLES:
            environment.remove(name)
        host_path = self._host_path()
        if host_path:
            environment.insert("PATH", host_path)
        for name in ("LD_LIBRARY_PATH", "PYTHONHOME", "PYTHONPATH"):
            original_name = f"APPIMAGE_ORIGINAL_{name}"
            original_value = os.environ.get(original_name)
            if original_value is not None:
                environment.insert(name, original_value)
            environment.remove(original_name)
        return environment

    def start_detached(self, command: LaunchCommand) -> bool:
        process = QProcess(self)
        process.setProgram(command.program)
        process.setArguments(list(command.arguments))
        if command.working_directory is not None:
            process.setWorkingDirectory(str(command.working_directory))
        process.setProcessEnvironment(self.process_environment())
        try:
            try:
                result = process.startDetached()
            except TypeError:
                result = QProcess.startDetached(
                    command.program,
                    list(command.arguments),
                    str(command.working_directory or ""),
                )
        finally:
            process.deleteLater()
        if isinstance(result, tuple):
            return bool(result[0])
        return bool(result)

    def open_path(self, path: str | Path) -> bool:
        """Open a regular file or folder with the host desktop default app."""
        target = absolute_user_path(path)
        if not target.exists():
            return self._fail(f"The path does not exist: {target}")
        if not self._open_with_host_default(str(target)):
            return self._fail(f"Could not open '{target}' with the host desktop.")
        return True

    def open_url(self, url: str) -> bool:
        """Open an HTTP(S) URL with the host default browser."""
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            return self._fail(f"Unsupported URL: {url}")
        if not self._open_with_host_default(url):
            return self._fail(f"Could not open '{url}' with the host desktop.")
        return True

    def open_in_external_editor(self, path: str | Path) -> bool:
        """Open source in a graphical host editor without routing back to JSTS."""
        target = absolute_user_path(path)
        if not target.is_file():
            return self._fail(f"The file does not exist: {target}")

        explicit = os.environ.get(EDITOR_OVERRIDE_VARIABLE, "").strip()
        if explicit:
            try:
                parts = self._split_editor_override(explicit)
            except ValueError as error:
                return self._fail(f"Invalid {EDITOR_OVERRIDE_VARIABLE} value: {error}")
            if parts:
                resolved = self._resolve_executable(parts[0])
                command = (
                    LaunchCommand(resolved, tuple(parts[1:] + [str(target)]), target.parent)
                    if resolved
                    else None
                )
                if command is not None and self._command_points_to_jsts(command, target):
                    return self._fail(
                        f"{EDITOR_OVERRIDE_VARIABLE} points to JSTS Pad itself; choose a different editor."
                    )
                if command is not None and self.start_detached(command):
                    return True

        # Prefer real external editors before consulting any desktop default.
        # Windows deliberately stops after known editors because routing through
        # the default .js/.ts association without independently verifying it can
        # recurse straight back into JSTS Pad. Linux retains the verified
        # xdg-mime fallback used since 0.1.8.
        for executable in self._known_external_editors():
            resolved = self._resolve_executable(executable)
            if resolved:
                command = LaunchCommand(resolved, (str(target),), target.parent)
                if not self._command_points_to_jsts(command, target) and self.start_detached(command):
                    return True

        if not self._is_windows():
            desktop = self._verified_desktop_editor_command(target)
            if desktop is not None and self.start_detached(desktop):
                return True

        return self._fail(
            "No external graphical editor could be started without routing back to JSTS Pad."
        )

    def _command_points_to_jsts(self, command: LaunchCommand, target: Path) -> bool:
        """Return True when an editor command explicitly launches this application."""
        program = (
            PureWindowsPath(command.program).name
            if self._is_windows()
            else Path(command.program).name
        ).casefold()
        if program in {"jsts-pad", "jsts-pad.exe", "jsts_pad", "jsts_pad.exe"}:
            return True
        launcher = (self.runtime_paths.launcher_root / "main.py").resolve(strict=False)
        # A source-mode override may be written as ``python /path/main.py``.
        if program.startswith(("python", "pypy")):
            for argument in command.arguments[:-1]:
                try:
                    if Path(argument).expanduser().resolve(strict=False) == launcher:
                        return True
                except (OSError, RuntimeError):
                    continue
        # The file being opened is expected as the final argument and must not
        # participate in self-detection merely because of its filename.
        return False


    @staticmethod
    def _is_windows() -> bool:
        return sys.platform == "win32"

    def _open_with_host_default(self, target: str) -> bool:
        """Open a path/URL through the native host association without a shell."""
        if self._is_windows():
            startfile = getattr(os, "startfile", None)
            if not callable(startfile):
                return False
            try:
                startfile(target)
            except OSError:
                return False
            return True
        command = self._desktop_open_command(target)
        return command is not None and self.start_detached(command)

    def _known_external_editors(self) -> tuple[str, ...]:
        if self._is_windows():
            return (
                "Code.exe",
                "code",
                "VSCodium.exe",
                "codium",
                "notepad++.exe",
                "notepad.exe",
            )
        return (
            "gnome-text-editor",
            "kate",
            "code",
            "codium",
            "gedit",
            "geany",
            "mousepad",
            "xed",
            "pluma",
        )

    def _split_editor_override(self, command: str) -> list[str]:
        if self._is_windows():
            return self._split_windows_command_line(command)
        return shlex.split(command)

    @staticmethod
    def _split_windows_command_line(command: str) -> list[str]:
        """Parse the Windows CRT quoting rules without invoking a command shell."""
        arguments: list[str] = []
        length = len(command)
        index = 0
        while index < length:
            while index < length and command[index].isspace():
                index += 1
            if index >= length:
                break
            current: list[str] = []
            quoted = False
            while index < length:
                character = command[index]
                if character.isspace() and not quoted:
                    break
                if character == "\\":
                    start = index
                    while index < length and command[index] == "\\":
                        index += 1
                    slash_count = index - start
                    if index < length and command[index] == '"':
                        current.extend("\\" * (slash_count // 2))
                        if slash_count % 2:
                            current.append('"')
                            index += 1
                        else:
                            quoted = not quoted
                            index += 1
                        continue
                    current.extend("\\" * slash_count)
                    continue
                if character == '"':
                    quoted = not quoted
                    index += 1
                    continue
                current.append(character)
                index += 1
            if quoted:
                raise ValueError("No closing quotation")
            arguments.append("".join(current))
            while index < length and command[index].isspace():
                index += 1
        return arguments

    @staticmethod
    def _desktop_id_points_to_jsts(desktop_id: str) -> bool:
        lowered = desktop_id.strip().casefold()
        if not lowered:
            return False
        return lowered in {
            "jsts-pad.desktop",
            "io.github.brunonlinespace.jsts-pad.desktop",
        } or "jsts-pad" in lowered or "jsts_pad" in lowered

    def _verified_desktop_editor_command(self, target: Path) -> LaunchCommand | None:
        desktop = self._desktop_open_command(str(target))
        if desktop is None:
            return None
        desktop_id = self._query_default_desktop_id(target)
        if desktop_id is None or self._desktop_id_points_to_jsts(desktop_id):
            return None
        return desktop

    def _query_default_desktop_id(self, target: Path) -> str | None:
        """Query xdg-mime without shell expansion; failure means no safe fallback."""
        xdg_mime = self._resolve_executable("xdg-mime")
        if not xdg_mime:
            return None
        environment = self._host_environment_mapping()
        try:
            filetype = subprocess.run(
                [xdg_mime, "query", "filetype", str(target)],
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                env=environment,
            )
            mime = filetype.stdout.strip() if filetype.returncode == 0 else ""
            if not mime:
                return None
            default = subprocess.run(
                [xdg_mime, "query", "default", mime],
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                env=environment,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if default.returncode != 0:
            return None
        desktop_id = default.stdout.strip()
        return desktop_id or None

    def _desktop_open_command(self, target: str) -> LaunchCommand | None:
        xdg_open = self._resolve_executable("xdg-open")
        if xdg_open:
            return LaunchCommand(xdg_open, (target,))
        gio = self._resolve_executable("gio")
        if gio:
            return LaunchCommand(gio, ("open", target))
        return None

    def _resolve_executable(self, executable: str) -> str | None:
        path = Path(executable).expanduser()
        if path.is_absolute():
            return str(path) if path.is_file() and os.access(path, os.X_OK) else None
        return shutil.which(executable, path=self._host_path())

    def _host_path(self) -> str | None:
        original = os.environ.get("APPIMAGE_ORIGINAL_PATH")
        if original:
            return original
        current = os.environ.get("PATH")
        if not current or (
            not self.runtime_paths.running_as_appimage
            and not self.runtime_paths.running_frozen
        ):
            return current
        blocked_roots = {
            str(self.runtime_paths.launcher_root),
            str(self.runtime_paths.package_root),
        }
        appdir = os.environ.get("APPDIR")
        if appdir:
            blocked_roots.add(str(Path(appdir).resolve(strict=False)))
        frozen_root = getattr(sys, "_MEIPASS", None)
        if frozen_root:
            blocked_roots.add(str(Path(frozen_root).resolve(strict=False)))
        clean_entries: list[str] = []
        for entry in current.split(os.pathsep):
            if not entry:
                continue
            resolved = str(Path(entry).expanduser().resolve(strict=False))
            if any(resolved == root or resolved.startswith(root + os.sep) for root in blocked_roots):
                continue
            clean_entries.append(entry)
        return os.pathsep.join(clean_entries)

    def _fail(self, message: str) -> bool:
        self.launch_error.emit(message)
        self.status_message.emit(message)
        return False
