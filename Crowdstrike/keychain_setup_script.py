#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
setup_crowdstrike_keychain.py

Einfaches Setup-Script zum Speichern der CrowdStrike API Credentials
in der macOS Keychain für den AutoPKG Processor.

Verwendung:
    python3 setup_crowdstrike_keychain.py
"""

import subprocess
import getpass
import sys
from pathlib import Path

# Diese müssen identisch mit dem Processor sein!
KEYCHAIN_SERVICE = "crowdstrike_falcon_api"
KEYCHAIN_ACCOUNT_ID = "api_client_id"
KEYCHAIN_ACCOUNT_SECRET = "api_client_secret"


def save_to_keychain(account, password):
    """Speichert Credentials in macOS Keychain mit Zugriff für Python."""
    try:
        # Prüfe ob bereits vorhanden und lösche
        try:
            subprocess.run(
                ["security", "find-generic-password", "-a", account, "-s", KEYCHAIN_SERVICE],
                check=True, capture_output=True
            )
            # Existiert bereits, lösche zuerst
            subprocess.run(
                ["security", "delete-generic-password", "-a", account, "-s", KEYCHAIN_SERVICE],
                check=True, capture_output=True
            )
            print(f"  ✓ Alten Eintrag gelöscht: {account}")
        except subprocess.CalledProcessError:
            pass  # Existiert noch nicht
        
        # Nur AutoPKG Python berechtigen
        autopkg_python = "/usr/local/autopkg/python"
        
        if not Path(autopkg_python).exists():
            print(f"  ⚠ Warnung: {autopkg_python} nicht gefunden!")
            print(f"  → Verwende aktuellen Python: {sys.executable}")
            autopkg_python = sys.executable
        
        # Erstelle Kommando mit -T Flag nur für AutoPKG Python
        cmd = [
            "security", "add-generic-password",
            "-a", account,
            "-s", KEYCHAIN_SERVICE,
            "-w", password,
            "-T", autopkg_python
        ]
        
        print(f"  → Zugriff erlaubt für: {autopkg_python}")
        
        # Führe Kommando aus
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"  ✓ Gespeichert: {account}")
            return True
        else:
            print(f"  ✗ Fehler beim Speichern: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Fehler: {e}")
        return False


def verify_keychain_entry(account):
    """Verifiziert, ob Eintrag im Keychain vorhanden ist."""
    try:
        result = subprocess.run(
            ["security", "find-generic-password", "-a", account, "-s", KEYCHAIN_SERVICE, "-w"],
            check=True, capture_output=True, text=True
        )
        return True
    except subprocess.CalledProcessError:
        return False


def main():
    print("\n" + "=" * 70)
    print("CrowdStrike Falcon API Credentials Setup für AutoPKG")
    print("=" * 70)
    print()
    print("Dieses Script speichert deine CrowdStrike API Credentials sicher")
    print("in der macOS Keychain für die Verwendung mit dem AutoPKG Processor.")
    print()
    print(f"Service Name: {KEYCHAIN_SERVICE}")
    print()
    
    # Eingabe der Credentials
    print("Bitte gib deine CrowdStrike API Credentials ein:")
    print()
    
    client_id = input("Client ID: ").strip()
    if not client_id:
        print("\n✗ Fehler: Client ID darf nicht leer sein.")
        sys.exit(1)
    
    client_secret = getpass.getpass("Client Secret: ").strip()
    if not client_secret:
        print("\n✗ Fehler: Client Secret darf nicht leer sein.")
        sys.exit(1)
    
    print()
    print("Speichere Credentials in Keychain...")
    print()
    
    # Speichere Client ID
    print(f"[1/2] Client ID speichern...")
    success_id = save_to_keychain(KEYCHAIN_ACCOUNT_ID, client_id)
    
    print()
    
    # Speichere Client Secret
    print(f"[2/2] Client Secret speichern...")
    success_secret = save_to_keychain(KEYCHAIN_ACCOUNT_SECRET, client_secret)
    
    print()
    print("-" * 70)
    
    if success_id and success_secret:
        print()
        print("✓ Setup erfolgreich abgeschlossen!")
        print()
        print("Die Credentials wurden in der Keychain gespeichert und können nun")
        print("vom AutoPKG Processor automatisch verwendet werden:")
        print()
        print("  autopkg run Crowdstrike.download")
        print()
        print("Auch LaunchAgents/Daemons können ohne Popup darauf zugreifen.")
        print()
        
        # Verifikation
        print("Verifikation...")
        if verify_keychain_entry(KEYCHAIN_ACCOUNT_ID):
            print("  ✓ Client ID im Keychain gefunden")
        else:
            print("  ✗ Client ID nicht gefunden!")
            
        if verify_keychain_entry(KEYCHAIN_ACCOUNT_SECRET):
            print("  ✓ Client Secret im Keychain gefunden")
        else:
            print("  ✗ Client Secret nicht gefunden!")
        print()
        
    else:
        print()
        print("✗ Fehler beim Speichern der Credentials.")
        print()
        print("Mögliche Ursachen:")
        print("  - Keychain ist gesperrt")
        print("  - Keine Berechtigung für security Kommando")
        print("  - System-Keychain-Zugriff eingeschränkt")
        print()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAbgebrochen.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unerwarteter Fehler: {e}")
        sys.exit(1)
