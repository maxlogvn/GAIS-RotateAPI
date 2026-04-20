"""
Tests cho key_store - module đọc/ghi dữ liệu API keys từ file YAML.

Các test kiểm tra:
- Load dữ liệu từ file YAML thành công
- Xử lý khi file không tồn tại
- Xử lý khi file YAML không hợp lệ
- Save dữ liệu ra file YAML
"""
import pytest
import os
import tempfile
from unittest.mock import patch
from ai_engine.key_manager.key_store import load_key_data, save_key_data


@pytest.fixture
def temp_key_file():
    """
    Fixture tạo file YAML tạm để test.
    
    Tạo file với nội dung YAML hợp lệ, sau đó xóa khi test xong.
    """
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        f.write("providers:\n  google:\n    api_keys:\n      - name: key1\n")
        temp_path = f.name
    yield temp_path
    os.unlink(temp_path)


class TestLoadKeyData:
    """Tests cho hàm load_key_data()."""
    
    def test_load_key_data_success(self, temp_key_file):
        """
        Test load dữ liệu từ file YAML hợp lệ.
        
        Mong đợi: Đọc thành công, trả về dict chứa key "providers".
        """
        with patch("ai_engine.key_manager.key_store.config") as mock_config:
            mock_config.KEY_FILE = temp_key_file
            data = load_key_data()
            assert data is not None
            assert "providers" in data

    def test_load_key_data_file_not_found(self):
        """
        Test load khi file không tồn tại.
        
        Mong đợi: Ném FileNotFoundError.
        """
        with patch("ai_engine.key_manager.key_store.config") as mock_config:
            mock_config.KEY_FILE = "/nonexistent/file.yaml"
            with pytest.raises(FileNotFoundError):
                load_key_data()

    def test_load_key_data_invalid_yaml(self):
        """
        Test load khi file YAML không hợp lệ.
        
        Mong đổi: Ném Exception do YAML parse lỗi.
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("invalid: yaml: content: [")
            temp_path = f.name

        try:
            with patch("ai_engine.key_manager.key_store.config") as mock_config:
                mock_config.KEY_FILE = temp_path
                with pytest.raises(Exception):
                    load_key_data()
        finally:
            os.unlink(temp_path)


class TestSaveKeyData:
    """Tests cho hàm save_key_data()."""
    
    def test_save_key_data(self, temp_key_file):
        """
        Test save dữ liệu ra file YAML.
        
        Mong đợi: File được ghi thành công, chứa dữ liệu đã save.
        """
        data = {"providers": {"google": {"api_keys": []}}}

        with patch("ai_engine.key_manager.key_store.config") as mock_config:
            mock_config.KEY_FILE = temp_key_file
            save_key_data(data)

        with open(temp_key_file, "r") as f:
            content = f.read()
            assert "google" in content