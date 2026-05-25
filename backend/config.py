
import os
from pathlib import Path
import yaml

BASE_DIR = Path(__file__).resolve().parent.parent

CONFIG_YAML_PATH = BASE_DIR / "config.yaml"
DEFAULT_CONFIG_YAML_PATH = BASE_DIR / "config.yaml.example"


def load_yaml_config():
    config_data = {}
    
    if CONFIG_YAML_PATH.exists():
        try:
            with open(CONFIG_YAML_PATH, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
                print(f"[Config] 成功从 {CONFIG_YAML_PATH} 加载YAML配置")
        except Exception as e:
            print(f"[Config] 加载YAML配置失败，使用环境变量: {e}")
    
    return config_data


yaml_config = load_yaml_config()


class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", yaml_config.get("secret_key", "your-secret-key-here"))
    DEBUG: bool = os.getenv("DEBUG", str(yaml_config.get("debug", True))).lower() == "true"
    
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    TEMP_DIR: Path = BASE_DIR / "temp"
    
    UPLOAD_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(exist_ok=True)
    TEMP_DIR.mkdir(exist_ok=True)
    
    VOLCENGINE_PROVIDER: str = "volcengine"
    
    VOLCENGINE_API_KEY: str = os.getenv(
        "VOLCENGINE_API_KEY", 
        yaml_config.get("volcengine", {}).get("api_key", "")
    )
    
    DOUBAO_SEED_2_LITE_MODEL_EP: str = os.getenv(
        "DOUBAO_SEED_2_LITE_MODEL_EP", 
        yaml_config.get("doubao_seed_2_lite", {}).get("model_ep", "")
    )
    
    VOLCENGINE_BASE_URL: str = os.getenv(
        "VOLCENGINE_BASE_URL", 
        yaml_config.get("volcengine", {}).get("base_url", "https://ark.cn-beijing.volces.com/api/v3")
    )
    
    LLM_TIMEOUT: int = int(os.getenv("LLM_TIMEOUT", str(yaml_config.get("llm_timeout", 120))))
    MAX_FILE_SIZE: int = 500 * 1024 * 1024
    
    print("[Config] 配置系统初始化完成 (YAML文件优先 + 环境变量覆盖)")


settings = Settings()
