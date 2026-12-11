import requests
import sys

url = 'https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe'
dest = r'C:\TH_bigdata\Docker_Desktop_Installer_x86_64.exe'

print('Starting download Docker Desktop x86_64 (Intel)...')
with requests.get(url, stream=True) as r:
    r.raise_for_status()
    total = int(r.headers.get('content-length', 0))
    downloaded = 0
    with open(dest, 'wb') as f:
        for chunk in r.iter_content(chunk_size=2*1024*1024):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if downloaded % (50*1024*1024) < 2*1024*1024:
                    print(f'Downloaded: {downloaded / 1024 / 1024:.1f} MB / {total / 1024 / 1024:.1f} MB')

print('Finished downloading Docker Desktop x86_64 successfully!')
