"""
Key Manager: Handles key validation and position calculation.
"""


class InvalidKeyError(Exception):
    """Raised when key format is invalid"""
    pass


class KeyManager:
    """
    Manages numeric keys for positional encoding.
    Keys contain digits 1-9 only (no 0, as position 0 would be invalid).
    """
    
    def __init__(self, key: str):
        """
        Initialize with numeric key string.
        
        Args:
            key: Numeric key string (digits 1-9 only)
            
        Examples:
            KeyManager("223")
            KeyManager("12345")
            KeyManager("999")
            
        Raises:
            InvalidKeyError: If key contains invalid characters
        """
        self.key = key
        self.validate_key()
    
    def validate_key(self):
        """
        Ensure key contains only digits 1-9 (position 0 invalid).
        
        Raises:
            InvalidKeyError: If key is empty or contains invalid characters
        """
        if not self.key:
            raise InvalidKeyError("Key cannot be empty")
        
        if not self.key.isdigit():
            raise InvalidKeyError(
                f"Key '{self.key}' contains non-numeric characters. "
                "Key must contain only digits 1-9."
            )
        
        if '0' in self.key:
            raise InvalidKeyError(
                f"Key '{self.key}' contains '0'. "
                "Key must contain only digits 1-9 (no 0)."
            )
    
    def get_position(self, char_index: int) -> int:
        """
        Get 0-based position for character at char_index.
        
        Args:
            char_index: Index of character in original text (0-based)
            
        Returns:
            0-based position where character should be placed in word
            
        Example:
            KeyManager("223").get_position(0) -> 1  # key[0]='2', position 1 (0-based)
            KeyManager("223").get_position(1) -> 1  # key[1]='2', position 1 (0-based)
            KeyManager("223").get_position(2) -> 2  # key[2]='3', position 2 (0-based)
            KeyManager("223").get_position(3) -> 1  # key[0]='2' (cycled), position 1 (0-based)
        """
        key_index = char_index % len(self.key)
        key_digit = int(self.key[key_index])
        # Convert 1-based key digit to 0-based position
        return key_digit - 1
    
    def get_key_digit(self, char_index: int) -> int:
        """
        Get the key digit (1-9) for character at index.
        
        Args:
            char_index: Index of character in original text (0-based)
            
        Returns:
            Key digit (1-9) for this character index
        """
        key_index = char_index % len(self.key)
        return int(self.key[key_index])

