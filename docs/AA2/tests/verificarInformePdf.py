from pathlib import Path
import subprocess
import tempfile

rutaPdf = Path("AA2_Pipeline_SistemaRestaurante.pdf")
assert rutaPdf.exists(), "Falta el PDF entregable"

with tempfile.TemporaryDirectory() as temporal:
    rutaTexto = Path(temporal) / "informe.txt"
    subprocess.run(
        ["pdftotext", "-layout", str(rutaPdf), str(rutaTexto)],
        check=True,
    )
    texto = " ".join(rutaTexto.read_text(encoding="utf-8").split())

for fragmento in [
    "VITE_API_URL: ${{ vars.VITE_API_URL || 'http://127.0.0.1:8000' }}",
    "cache-dependency-path: Front/pnpm-lock.yaml",
    "DB_NAME: sigr_ci",
    "DB_PASSWORD: ci-only",
    "cd Back",
    "manage.py check --deploy",
    "Los fallos se documentan por escrito; no se crearon commits ni runs rojos para provocarlos",
    "45705545987",
]:
    assert fragmento in texto, fragmento

assert "Pages:" in subprocess.check_output(
    ["pdfinfo", str(rutaPdf)], text=True
)
