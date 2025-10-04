# Instrucciones para crear ejecutable (.exe)

## Método 1: PyInstaller básico (recomendado)

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Crear ejecutable:**
   ```bash
   pyinstaller --onefile --windowed --name="TradingCalculator" main.py
   ```

3. **El ejecutable se encuentra en:**
   ```
   dist/TradingCalculator.exe
   ```

## Método 2: PyInstaller con configuración avanzada

```bash
pyinstaller --onefile --windowed --name="TradingCalculator" --icon=assets/icon.ico --add-data "assets;assets" main.py
```

## Método 3: Usar archivo .spec (incluido)

```bash
pyinstaller TradingCalculator.spec
```

## Solución de problemas

### Error "Module not found"
- Asegúrate de que todas las dependencias estén instaladas
- Usa entorno virtual: `python -m venv venv && venv\Scripts\activate`

### Ejecutable muy grande
- Usar `--exclude-module` para excluir módulos innecesarios:
```bash
pyinstaller --onefile --windowed --exclude-module matplotlib --exclude-module scipy main.py
```

### Error de DLL faltante
- Instalar Microsoft Visual C++ Redistributable
- Usar `--onedir` en lugar de `--onefile` para debugging

## Comandos completos paso a paso:

```powershell
# 1. Activar entorno virtual (si usas uno)
.venv\Scripts\Activate.ps1

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear ejecutable
pyinstaller --onefile --windowed --name="TradingCalculator" main.py

# 4. Probar ejecutable
dist\TradingCalculator.exe
```

## Crear instalador (opcional)

### Usando Inno Setup:

1. **Descargar e instalar Inno Setup:** https://jrsoftware.org/isdl.php

2. **Crear script .iss:**
```iss
[Setup]
AppName=Trading Calculator
AppVersion=1.0
DefaultDirName={pf}\TradingCalculator
DefaultGroupName=Trading Calculator
OutputDir=installer
OutputBaseFilename=TradingCalculator_Setup

[Files]
Source: "dist\TradingCalculator.exe"; DestDir: "{app}"

[Icons]
Name: "{group}\Trading Calculator"; Filename: "{app}\TradingCalculator.exe"
Name: "{commondesktop}\Trading Calculator"; Filename: "{app}\TradingCalculator.exe"
```

3. **Compilar instalador en Inno Setup**

## Optimizaciones adicionales

### Reducir tamaño del ejecutable:
```bash
pyinstaller --onefile --windowed --optimize=2 --strip main.py
```

### Incluir solo lo necesario:
```bash
pyinstaller --onefile --windowed --exclude-module matplotlib --exclude-module scipy --exclude-module PIL main.py
```

### Para debugging:
```bash
pyinstaller --onedir --console main.py
```