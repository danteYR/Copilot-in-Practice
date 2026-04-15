"""
Item Management System - Refactored Version

A simple command-line application for managing items with authentication,
supporting add, show, and save operations. This refactored version follows
SOLID principles with proper error handling and security practices.
"""

import datetime
import json
import os
from typing import Dict, List, Optional
from pathlib import Path


class Item:
    """
    Represents a single item in the system.
    
    Attributes:
        id: Unique identifier for the item
        value: The item's content/value
        created_at: Timestamp when the item was created
    """
    
    def __init__(self, item_id: int, value: str, created_at: Optional[str] = None):
        """
        Initialize a new Item.
        
        Args:
            item_id: Unique identifier for the item
            value: The content/value of the item
            created_at: Optional timestamp (defaults to current time)
        """
        self.id = item_id
        self.value = value
        self.created_at = created_at or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict[str, any]:
        """Convert item to dictionary representation."""
        return {
            'id': self.id,
            'value': self.value,
            'created_at': self.created_at
        }
    
    def __str__(self) -> str:
        """Return formatted string representation of the item."""
        return f"Item: {self.id} - {self.value} at {self.created_at}"


class DataPersistence:
    """
    Handles data persistence operations with proper error handling.
    
    Responsible for saving and loading items to/from persistent storage.
    """
    
    def __init__(self, filepath: str = "data.json"):
        """
        Initialize the data persistence handler.
        
        Args:
            filepath: Path to the data file (default: data.json)
        """
        self.filepath = Path(filepath)
    
    def save(self, items: List[Dict]) -> bool:
        """
        Save items to file with proper error handling.
        
        Args:
            items: List of item dictionaries to save
            
        Returns:
            True if save was successful, False otherwise
        """
        try:
            with open(self.filepath, 'w', encoding='utf-8') as file:
                json.dump(items, file, indent=2)
            return True
        except (IOError, OSError) as e:
            print(f"Error saving data: {e}")
            return False
    
    def load(self) -> List[Dict]:
        """
        Load items from file with proper error handling.
        
        Returns:
            List of item dictionaries, or empty list if file doesn't exist or error occurs
        """
        try:
            if self.filepath.exists():
                with open(self.filepath, 'r', encoding='utf-8') as file:
                    return json.load(file)
        except (IOError, OSError, json.JSONDecodeError) as e:
            print(f"Error loading data: {e}")
        return []


class ItemManager:
    """
    Manages the collection of items with add, show, and save operations.
    
    Encapsulates all item-related business logic following Single Responsibility Principle.
    """
    
    def __init__(self, persistence: DataPersistence):
        """
        Initialize the item manager.
        
        Args:
            persistence: DataPersistence instance for handling storage operations
        """
        self.items: List[Item] = []
        self.persistence = persistence
        self._load_items()
    
    def _load_items(self) -> None:
        """Load existing items from persistent storage."""
        data = self.persistence.load()
        self.items = [
            Item(item['id'], item['value'], item.get('created_at'))
            for item in data
        ]
    
    def add_item(self, value: str) -> None:
        """
        Add a new item to the collection.
        
        Args:
            value: The value/content of the item to add
        """
        if not value or not value.strip():
            print("Error: Item value cannot be empty.")
            return
        
        item_id = len(self.items) + 1
        new_item = Item(item_id, value.strip())
        self.items.append(new_item)
        print("Item added successfully.")
    
    def show_items(self) -> None:
        """Display all items in the collection."""
        if not self.items:
            print("No items to display.")
            return
        
        print("\n--- Items ---")
        for item in self.items:
            print(item)
        print("-------------\n")
    
    def save_items(self) -> None:
        """Save all items to persistent storage."""
        items_data = [item.to_dict() for item in self.items]
        if self.persistence.save(items_data):
            print("Items saved successfully.")
        else:
            print("Failed to save items.")


class Authenticator:
    """
    Handles user authentication with configurable credentials.
    
    Manages credential verification with improved security practices.
    """
    
    def __init__(self, username: str = None, password: str = None):
        """
        Initialize the authenticator.
        
        Args:
            username: Valid username (loads from environment if not provided)
            password: Valid password (loads from environment if not provided)
        """
        # Load credentials from environment variables or use defaults
        self.username = username or os.getenv('APP_USERNAME', 'admin')
        self.password = password or os.getenv('APP_PASSWORD', '12345')
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Verify user credentials.
        
        Args:
            username: Username to verify
            password: Password to verify
            
        Returns:
            True if credentials are valid, False otherwise
            
        Note:
            In production, passwords should be hashed using bcrypt or similar.
            Current implementation is for educational purposes only.
        """
        return username == self.username and password == self.password


class Application:
    """
    Main application controller coordinating all components.
    
    Follows Dependency Inversion Principle by depending on abstractions.
    """
    
    def __init__(self, item_manager: ItemManager, authenticator: Authenticator):
        """
        Initialize the application.
        
        Args:
            item_manager: ItemManager instance for handling items
            authenticator: Authenticator instance for handling authentication
        """
        self.item_manager = item_manager
        self.authenticator = authenticator
    
    def run(self) -> None:
        """Run the main application loop."""
        print("=== Item Management System ===\n")
        
        # Authentication
        username = input("User: ")
        password = input("Pass: ")
        
        if not self.authenticator.authenticate(username, password):
            print("Authentication failed. Access denied.")
            return
        
        print("Welcome! Authentication successful.\n")
        
        # Main command loop
        while True:
            cmd = input("What to do? (add/show/save/exit): ").strip().lower()
            
            if cmd == "exit":
                print("Goodbye!")
                break
            elif cmd == "add":
                value = input("Value: ")
                self.item_manager.add_item(value)
            elif cmd == "show":
                self.item_manager.show_items()
            elif cmd == "save":
                self.item_manager.save_items()
            else:
                print(f"Unknown command: '{cmd}'. Valid commands: add, show, save, exit")


def main() -> None:
    """
    Application entry point.
    
    Initializes all components and starts the application.
    """
    # Initialize components with dependency injection
    persistence = DataPersistence("data.json")
    item_manager = ItemManager(persistence)
    authenticator = Authenticator()
    app = Application(item_manager, authenticator)
    
    # Run the application
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted. Exiting...")
    except Exception as e:
        print(f"\nUnexpected error: {e}")


if __name__ == "__main__":
    main()