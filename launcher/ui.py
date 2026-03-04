from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox, ttk

from launcher.account_manager import AccountManager
from launcher.auth import Auth0MicrosoftLogin
from launcher.installer import Installer
from launcher.models import InstallProfile
from launcher.version_sources import (
    fetch_fabric_versions,
    fetch_forge_versions,
    fetch_neoforge_versions,
    fetch_vanilla_versions,
)


class LauncherUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hung Launcher Core")
        self.geometry("760x520")

        self.account_manager = AccountManager()
        self.installer = Installer()

        self._build()
        self.refresh_accounts()

    def _build(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        self.account_tab = ttk.Frame(notebook)
        self.install_tab = ttk.Frame(notebook)
        self.launch_tab = ttk.Frame(notebook)

        notebook.add(self.account_tab, text="Accounts")
        notebook.add(self.install_tab, text="Install")
        notebook.add(self.launch_tab, text="Launch")

        self._build_account_tab()
        self._build_install_tab()
        self._build_launch_tab()

    def _build_account_tab(self) -> None:
        frm = self.account_tab

        ttk.Label(frm, text="Microsoft login via Auth0 (Windows friendly)").pack(anchor="w", padx=12, pady=(12, 4))
        ttk.Button(frm, text="Login with Microsoft", command=self.microsoft_login).pack(anchor="w", padx=12)

        offline_row = ttk.Frame(frm)
        offline_row.pack(fill=tk.X, padx=12, pady=12)
        ttk.Label(offline_row, text="Offline username:").pack(side=tk.LEFT)
        self.offline_username = tk.StringVar(value="Player")
        ttk.Entry(offline_row, textvariable=self.offline_username, width=24).pack(side=tk.LEFT, padx=8)
        ttk.Button(offline_row, text="Create Offline Account (requires Microsoft)", command=self.create_offline).pack(side=tk.LEFT)

        ttk.Label(frm, text="Saved accounts").pack(anchor="w", padx=12)
        self.accounts_list = tk.Listbox(frm, height=12)
        self.accounts_list.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

    def _build_install_tab(self) -> None:
        frm = self.install_tab
        row = ttk.Frame(frm)
        row.pack(fill=tk.X, padx=12, pady=12)

        ttk.Label(row, text="Loader:").grid(row=0, column=0, sticky="w")
        self.loader_var = tk.StringVar(value="vanilla")
        self.loader_combo = ttk.Combobox(row, textvariable=self.loader_var, state="readonly", values=["vanilla", "forge", "fabric", "neoforge"])
        self.loader_combo.grid(row=0, column=1, padx=8)
        self.loader_combo.bind("<<ComboboxSelected>>", lambda _: self.refresh_versions())

        ttk.Label(row, text="Version:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.version_var = tk.StringVar()
        self.version_combo = ttk.Combobox(row, textvariable=self.version_var, width=40)
        self.version_combo.grid(row=1, column=1, padx=8, pady=(8, 0), sticky="w")

        ttk.Label(row, text="Install path:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.path_var = tk.StringVar(value="./instances/default")
        ttk.Entry(row, textvariable=self.path_var, width=44).grid(row=2, column=1, padx=8, pady=(8, 0), sticky="w")

        ttk.Button(frm, text="Refresh Versions", command=self.refresh_versions).pack(anchor="w", padx=12)
        ttk.Button(frm, text="Install Selected Profile", command=self.install_profile).pack(anchor="w", padx=12, pady=8)

        self.install_status = tk.Text(frm, height=12)
        self.install_status.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self.refresh_versions()

    def _build_launch_tab(self) -> None:
        frm = self.launch_tab
        ttk.Label(frm, text="Launcher status").pack(anchor="w", padx=12, pady=(12, 4))
        self.launch_label = ttk.Label(frm, text="Ready. Install a profile and choose an account.")
        self.launch_label.pack(anchor="w", padx=12)

        ttk.Button(frm, text="Launch (placeholder)", command=self.launch_placeholder).pack(anchor="w", padx=12, pady=8)

    def refresh_accounts(self) -> None:
        self.accounts_list.delete(0, tk.END)
        for account in self.account_manager.list_accounts():
            self.accounts_list.insert(tk.END, f"{account.account_type}: {account.username}")

    def microsoft_login(self) -> None:
        domain = os.getenv("AUTH0_DOMAIN", "")
        client_id = os.getenv("AUTH0_CLIENT_ID", "")
        audience = os.getenv("AUTH0_AUDIENCE", "")
        if not domain or not client_id:
            messagebox.showerror("Config missing", "Set AUTH0_DOMAIN and AUTH0_CLIENT_ID environment variables.")
            return

        try:
            result = Auth0MicrosoftLogin(domain=domain, client_id=client_id, audience=audience or None).login()
            self.account_manager.add_microsoft_account(
                username=result.username,
                access_token=result.access_token,
                refresh_token=result.refresh_token,
                microsoft_sub=result.microsoft_sub,
            )
            self.refresh_accounts()
            messagebox.showinfo("Success", f"Logged in as {result.username}")
        except Exception as exc:  # UI feedback boundary
            messagebox.showerror("Login failed", str(exc))

    def create_offline(self) -> None:
        username = self.offline_username.get().strip()
        if not username:
            messagebox.showerror("Input error", "Offline username cannot be empty.")
            return

        microsoft = self.account_manager.first_microsoft_account()
        try:
            self.account_manager.add_offline_account(username, microsoft.microsoft_sub if microsoft else None)
            self.refresh_accounts()
            messagebox.showinfo("Offline account created", f"Offline account {username} created.")
        except ValueError as exc:
            messagebox.showerror("Microsoft login required", str(exc))

    def refresh_versions(self) -> None:
        loader = self.loader_var.get()
        try:
            if loader == "vanilla":
                versions = fetch_vanilla_versions()
            elif loader == "fabric":
                versions = fetch_fabric_versions()
            elif loader == "forge":
                versions = fetch_forge_versions()
            else:
                versions = fetch_neoforge_versions()

            self.version_combo["values"] = versions
            if versions:
                self.version_var.set(versions[0])
        except Exception as exc:  # network boundary
            self.install_status.insert(tk.END, f"Failed to fetch versions for {loader}: {exc}\n")

    def install_profile(self) -> None:
        loader = self.loader_var.get()
        version = self.version_var.get().strip()
        path = self.path_var.get().strip()

        if not version:
            messagebox.showerror("Input error", "Select a version to install.")
            return

        profile = InstallProfile(
            minecraft_version=version,
            loader=loader,
            loader_version=version if loader != "vanilla" else None,
            install_path=path,
        )
        manifest = self.installer.install(profile)
        self.install_status.insert(tk.END, f"Installed {loader} profile at {manifest}\n")

    def launch_placeholder(self) -> None:
        self.launch_label.configure(text="Launch requested. Hook Java runtime + auth session here.")


def run() -> None:
    app = LauncherUI()
    app.mainloop()
