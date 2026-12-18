import requests
import pandas as pd

# URL pública del dataset de Best of JS
url = "https://bestofjs.org/data/projects.json"

print("Descargando base de conocimientos...")
response = requests.get(url)
data = response.json()

projects_data = []

for p in data['projects']:
    # Filtramos por proyectos con buena adopción (ej. > 2000 estrellas)
    if p.get('stars', 0) > 2000:
        projects_data.append({
            'name': p.get('name'),
            'stars': p.get('stars'),
            'url': p.get('url'),
            'description': p.get('description'),
            'tags': p.get('tags'),  # Aquí vienen categorías como 'framework', 'ui', 'db'
            'last_commit': p.get('pushed_at'), # Útil para tu variable M (Mantenimiento)
            'monthly_growth': p.get('trends', {}).get('monthly') # Útil para variable T (Talento)
        })

# Crear DataFrame y guardar en CSV
df = pd.DataFrame(projects_data)
df.to_csv("base_conocimientos_rapida.csv", index=False)
print(f"¡Listo! Se guardaron {len(df)} tecnologías de alta calidad.")