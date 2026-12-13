#!/usr/bin/env python3
from __future__ import annotations

import re
import time
from typing import Optional

import pexpect


PROMPT = re.compile(
    r"(?m)(?:[A-Za-z0-9_.-]+@)?[A-Za-z0-9_.:~-]+(?:\([^\r\n)]*\))?[#$>]\s*$"
)


class ConsoleError(RuntimeError):
    """Raised when a GNS3 device console session cannot be completed."""


class GNS3ConsoleSession:
    """GNS3 QEMU Telnet-console client using the system telnet client."""

    def __init__(
        self,
        host: str,
        port: int,
        connect_timeout: float = 15.0,
        boot_timeout: float = 180.0,
        login_username: Optional[str] = None,
        login_password: Optional[str] = None,
    ):
        self.host = host
        self.port = port
        self.connect_timeout = connect_timeout
        self.boot_timeout = boot_timeout
        self.login_username = login_username
        self.login_password = login_password
        self.child: Optional[pexpect.spawn] = None

    def connect(self, project_id: str, node_id: str) -> "GNS3ConsoleSession":
        # IDs are accepted for compatibility with the GNS3 API layer.
        del project_id, node_id

        try:
            self.child = pexpect.spawn(
                "/usr/bin/telnet",
                [self.host, str(self.port)],
                encoding="utf-8",
                codec_errors="ignore",
                timeout=1.0,
                echo=True,
            )
        except Exception as exc:
            raise ConsoleError(f"Cannot start telnet client: {exc}") from exc

        deadline = time.monotonic() + self.boot_timeout
        output = ""
        login_attempts = 0
        login_prompt = re.compile(r"(?m)[A-Za-z0-9_.-]+ login:\s*$")
        password_prompt = re.compile(r"(?i)password:\s*$")
        while time.monotonic() < deadline:
            try:
                index = self.child.expect(
                    [login_prompt, password_prompt, PROMPT],
                    timeout=1.0,
                )
                output += self.child.before or ""
                output += self.child.after or ""

                if index == 0:
                    if not self.login_username:
                        raise ConsoleError(
                            f"Console requested login on {self.host}:{self.port}"
                        )
                    if login_attempts >= 3:
                        raise ConsoleError("Too many console login attempts")
                    self.child.sendline(self.login_username)
                    login_attempts += 1
                    continue

                if index == 1:
                    if self.login_password is None:
                        raise ConsoleError(
                            f"Console requested a password on {self.host}:{self.port}"
                        )
                    self.child.sendline(self.login_password)
                    continue

                return self
            except pexpect.TIMEOUT:
                output += self.child.before or ""
                try:
                    self.child.send("\r")
                except Exception as exc:
                    raise ConsoleError(f"Cannot wake console: {exc}") from exc
            except pexpect.EOF as exc:
                output += self.child.before or ""
                raise ConsoleError(
                    f"Telnet console closed before prompt: {output[-1000:]!r}"
                ) from exc
        self.close()
        raise ConsoleError(
            f"Timed out waiting for device prompt on {self.host}:{self.port}"
        )

    def __enter__(self) -> "GNS3ConsoleSession":
        if self.child is None:
            raise ConsoleError(
                "Call connect(project_id, node_id) before entering context"
            )
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @staticmethod
    def clean(text: str) -> str:
        text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
        return text.replace("\x00", "")

    @staticmethod
    def prompt_seen(text: str) -> bool:
        return PROMPT.search(text) is not None

    def close(self) -> None:
        if self.child is not None:
            try:
                self.child.close(force=True)
            except Exception:
                pass
            finally:
                self.child = None

    def send(
        self,
        command: str,
        read_timeout: float = 20.0,
        expect_prompt: bool = True,
    ) -> str:
        if self.child is None:
            raise ConsoleError("Console is not connected")

        try:
            self.child.sendline(command)
        except Exception as exc:
            raise ConsoleError(f"Console send failed: {exc}") from exc

        if not expect_prompt:
            try:
                data = self.child.read_nonblocking(
                    size=4096, timeout=read_timeout
                )
            except (pexpect.TIMEOUT, pexpect.EOF):
                data = ""
            return self.clean(data)

        # Consume the echoed command before matching the resulting prompt.
        try:
            self.child.expect(
                re.escape(command),
                timeout=min(read_timeout, 5.0),
            )
        except pexpect.TIMEOUT:
            # Some consoles do not echo commands.
            pass
        except pexpect.EOF as exc:
            raise ConsoleError(
                f"Console closed while running {command!r}"
            ) from exc
        try:
            self.child.expect(PROMPT, timeout=read_timeout)
        except pexpect.TIMEOUT as exc:
            raise ConsoleError(
                f"Timed out waiting for command prompt after {command!r}"
            ) from exc
        except pexpect.EOF as exc:
            raise ConsoleError(
                f"Console closed while running {command!r}"
            ) from exc

        text = (self.child.before or "") + (self.child.after or "")
        return self.clean(text)

    def send_many(
        self,
        commands: list[str],
        read_timeout_each: float = 20.0,
    ) -> list[str]:
        return [
            self.send(command, read_timeout=read_timeout_each)
            for command in commands
        ]


ConsoleSession = GNS3ConsoleSession
