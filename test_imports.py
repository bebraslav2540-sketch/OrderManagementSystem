print("Проверка установки библиотек...")

try:
    import pandas
    print("✓ pandas установлен")
except ImportError:
    print("✗ pandas НЕ установлен")

try:
    import matplotlib
    print("✓ matplotlib установлен")
except ImportError:
    print("✗ matplotlib НЕ установлен")

try:
    import seaborn
    print("✓ seaborn установлен")
except ImportError:
    print("✗ seaborn НЕ установлен")

try:
    import networkx
    print("✓ networkx установлен")
except ImportError:
    print("✗ networkx НЕ установлен")

print("\nПроверка завершена!")