"""
User Preferences System
Defines all configurable user preferences with validation
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field


# ============================================================================
# Preference Schemas
# ============================================================================

class FileOrganizationPreferences(BaseModel):
    """How user wants files organized"""
    method: Literal["by_type", "by_date", "by_project", "custom"] = "by_type"
    auto_execute: bool = False
    create_folders: bool = True
    handle_duplicates: Literal["skip", "rename", "replace"] = "rename"


class ConfirmationPreferences(BaseModel):
    """When to ask for user confirmation"""
    level: Literal["all", "medium_and_high", "high_only", "none"] = "medium_and_high"
    timeout_seconds: int = Field(default=30, ge=10, le=120)
    auto_approve_learned: bool = False  # Auto-approve if learned safe before


class NotificationPreferences(BaseModel):
    """Notification settings"""
    on_completion: bool = True
    on_error: bool = True
    on_drift: bool = True
    on_safety_warning: bool = True
    sound_enabled: bool = False


class UIPreferences(BaseModel):
    """User interface preferences"""
    theme: Literal["dark", "light", "system"] = "dark"
    show_technical_details: bool = False
    show_confidence_scores: bool = True
    compact_mode: bool = False
    animations_enabled: bool = True


class PrivacyPreferences(BaseModel):
    """Privacy and data collection preferences"""
    save_history: bool = True
    share_anonymous_stats: bool = False
    remember_preferences: bool = True
    auto_update_context: bool = True


class UserPreferences(BaseModel):
    """Complete user preferences"""
    file_organization: FileOrganizationPreferences = FileOrganizationPreferences()
    confirmation: ConfirmationPreferences = ConfirmationPreferences()
    notifications: NotificationPreferences = NotificationPreferences()
    ui: UIPreferences = UIPreferences()
    privacy: PrivacyPreferences = PrivacyPreferences()


# ============================================================================
# Preference Helper Functions
# ============================================================================

def should_confirm_action(risk_level: str, preferences: UserPreferences) -> bool:
    """
    Determine if user confirmation is needed based on preferences
    
    Args:
        risk_level: "SAFE", "MEDIUM", or "HIGH"
        preferences: User's confirmation preferences
    
    Returns:
        True if confirmation needed, False otherwise
    """
    level = preferences.confirmation.level
    
    if level == "none":
        return False
    elif level == "all":
        return True
    elif level == "high_only":
        return risk_level == "HIGH"
    else:  # medium_and_high
        return risk_level in ["MEDIUM", "HIGH"]


def get_notification_message(
    event_type: str,
    details: str,
    preferences: UserPreferences
) -> Optional[str]:
    """
    Get notification message if user wants to be notified
    
    Args:
        event_type: "completion", "error", "drift", "safety_warning"
        details: Specific details of the event
        preferences: User's notification preferences
    
    Returns:
        Notification message or None if notifications disabled
    """
    notif_prefs = preferences.notifications
    
    should_notify = {
        "completion": notif_prefs.on_completion,
        "error": notif_prefs.on_error,
        "drift": notif_prefs.on_drift,
        "safety_warning": notif_prefs.on_safety_warning
    }.get(event_type, False)
    
    if not should_notify:
        return None
    
    # Format message based on type
    messages = {
        "completion": f"✅ Task completed: {details}",
        "error": f"❌ Error occurred: {details}",
        "drift": f"⚠️ Execution drift detected: {details}",
        "safety_warning": f"🛡️ Safety warning: {details}"
    }
    
    return messages.get(event_type, details)


def apply_file_organization_method(
    files: list,
    method: str,
    preferences: FileOrganizationPreferences
) -> dict:
    """
    Organize files according to user preference
    
    Args:
        files: List of file paths
        method: Organization method (overrides preference if provided)
        preferences: User's file organization preferences
    
    Returns:
        Dictionary mapping destination folders to file lists
    """
    method = method or preferences.method
    
    if method == "by_type":
        return _organize_by_type(files)
    elif method == "by_date":
        return _organize_by_date(files)
    elif method == "by_project":
        return _organize_by_project(files)
    else:
        return {"Organized": files}


def _organize_by_type(files: list) -> dict:
    """Group files by extension"""
    organized = {}
    
    type_mapping = {
        ".pdf": "Documents",
        ".docx": "Documents",
        ".txt": "Documents",
        ".jpg": "Images",
        ".png": "Images",
        ".mp4": "Videos",
        ".mp3": "Music",
        ".zip": "Archives"
    }
    
    for file in files:
        ext = file.suffix.lower()
        folder = type_mapping.get(ext, "Other")
        
        if folder not in organized:
            organized[folder] = []
        organized[folder].append(file)
    
    return organized


def _organize_by_date(files: list) -> dict:
    """Group files by modification date"""
    from datetime import datetime
    import os
    
    organized = {}
    
    for file in files:
        try:
            mtime = os.path.getmtime(file)
            date = datetime.fromtimestamp(mtime)
            folder = date.strftime("%Y-%m")  # e.g., "2026-02"
            
            if folder not in organized:
                organized[folder] = []
            organized[folder].append(file)
        except:
            if "Unknown" not in organized:
                organized["Unknown"] = []
            organized["Unknown"].append(file)
    
    return organized


def _organize_by_project(files: list) -> dict:
    """Group files by detected project names"""
    # Simplified: looks for common project keywords in filenames
    organized = {}
    
    project_keywords = ["project", "work", "personal", "school", "thesis"]
    
    for file in files:
        filename = file.name.lower()
        
        matched = False
        for keyword in project_keywords:
            if keyword in filename:
                if keyword.title() not in organized:
                    organized[keyword.title()] = []
                organized[keyword.title()].append(file)
                matched = True
                break
        
        if not matched:
            if "Other" not in organized:
                organized["Other"] = []
            organized["Other"].append(file)
    
    return organized


# ============================================================================
# Default Preferences
# ============================================================================

DEFAULT_PREFERENCES = UserPreferences()

POWER_USER_PREFERENCES = UserPreferences(
    confirmation=ConfirmationPreferences(
        level="high_only",
        auto_approve_learned=True
    ),
    ui=UIPreferences(
        show_technical_details=True,
        compact_mode=True
    )
)

CAUTIOUS_USER_PREFERENCES = UserPreferences(
    confirmation=ConfirmationPreferences(
        level="all",
        timeout_seconds=60
    ),
    notifications=NotificationPreferences(
        sound_enabled=True
    )
)


# ============================================================================
# Usage Examples
# ============================================================================

if __name__ == "__main__":
    # Create preferences
    prefs = UserPreferences()
    
    # Check if confirmation needed
    needs_confirm = should_confirm_action("HIGH", prefs)
    print(f"Needs confirmation for HIGH risk: {needs_confirm}")
    
    # Get notification
    notif = get_notification_message(
        "completion",
        "Organized 15 files",
        prefs
    )
    print(f"Notification: {notif}")
    
    # Export to JSON
    print("\nPreferences JSON:")
    print(prefs.model_dump_json(indent=2))
