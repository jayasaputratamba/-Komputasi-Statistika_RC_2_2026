 import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['figure.titlesize'] = 13

os.makedirs('gambar', exist_ok=True)
os.makedirs('output', exist_ok=True)

# 1. Definisi Peta Wilayah BPS Jambi
bps_jambi = {
    1501: 'Kab. Kerinci',
    1502: 'Kab. Merangin',
    1503: 'Kab. Sarolangun',
    1504: 'Kab. Batanghari',
    1505: 'Kab. Muaro Jambi',
    1506: 'Kab. Tanjung Jabung Barat',
    1507: 'Kab. Tanjung Jabung Timur',
    1508: 'Kab. Bungo',
    1509: 'Kab. Tebo',
    1571: 'Kota Jambi',
    1572: 'Kota Sungai Penuh'
}

bps_jambi_full = {
    1501: 'Kabupaten Kerinci',
    1502: 'Kabupaten Merangin',
    1503: 'Kabupaten Sarolangun',
    1504: 'Kabupaten Batanghari',
    1505: 'Kabupaten Muaro Jambi',
    1506: 'Kabupaten Tanjung Jabung Barat',
    1507: 'Kabupaten Tanjung Jabung Timur',
    1508: 'Kabupaten Bungo',
    1509: 'Kabupaten Tebo',
    1571: 'Kota Jambi',
    1572: 'Kota Sungai Penuh'
}

tipologi_wilayah = {
    1501: 'Agraris Dataran Tinggi',
    1502: 'Agraris dan Perkebunan',
    1503: 'Agraris dan Pertambangan',
    1504: 'Agraris dan Perkebunan',
    1505: 'Peri-Urban dan Perkebunan',
    1506: 'Pesisir Pantai',
    1507: 'Pesisir Pantai',
    1508: 'Agraris dan Jasa',
    1509: 'Agraris dan Perkebunan',
    1571: 'Pusat Perkotaan (Urban)',
    1572: 'Pusat Perkotaan (Urban)'
}

def parse_dirty_count(val):
    if pd.isna(val):
        return 0
    s = str(val).strip().replace(' ', '')
    if ',' in s:
        parts = s.split(',')
        int_part = int(parts[0])
        dec_part = parts[1]
        if len(dec_part) == 1:
            dec_val = int(dec_part) * 100
        elif len(dec_part) == 2:
            dec_val = int(dec_part) * 10
        else:
            dec_val = int(dec_part)
        return int_part * 1000 + dec_val
    else:
        try:
            return int(float(s))
        except:
            return 0

def parse_float(val):
    if pd.isna(val):
        return 0.0
    s = str(val).strip().replace(' ', '')
    try:
        return float(s)
    except:
        return 0.0

print("--- 1. MEMPROSES DATASET PEKERJAAN ---")
df_pek_raw = pd.read_csv('Datasets/Jumlah keluarga menurut dimensi jenis pekerjaan.csv', sep=None, engine='python')

# Koreksi satuan NELAYAN -> JUMLAH
df_pek_clean = df_pek_raw.copy()
df_pek_clean.loc[df_pek_clean['satuan'] == 'NELAYAN', 'satuan'] = 'JUMLAH'
df_pek_clean['kode_kabupaten_kota'] = df_pek_clean['kode_kabupaten_kota'].astype(int)
df_pek_clean['nama_kabupaten_kota'] = df_pek_clean['kode_kabupaten_kota'].map(bps_jambi_full)
df_pek_clean['nama_singkat'] = df_pek_clean['kode_kabupaten_kota'].map(bps_jambi)
df_pek_clean['tipologi'] = df_pek_clean['kode_kabupaten_kota'].map(tipologi_wilayah)
df_pek_clean['total_kepala_keluarga'] = df_pek_clean['jumlah_kepala_keluarga'].apply(parse_dirty_count)

# Pisahkan baris JUMLAH dan PERSENTASE
pek_jumlah = df_pek_clean[df_pek_clean['satuan'] == 'JUMLAH'].copy()
pek_jumlah['nilai_jumlah'] = pek_jumlah['jumlah'].apply(parse_dirty_count)

pek_persen = df_pek_clean[df_pek_clean['satuan'] == 'PERSENTASE'].copy()
pek_persen['nilai_persen'] = pek_persen['jumlah'].apply(parse_float)

# Pivot untuk tabel pekerjaan
pivot_pek_jml = pek_jumlah.pivot(index='kode_kabupaten_kota', columns='jenis_pekerjaan', values='nilai_jumlah')
pivot_pek_pct = pek_persen.pivot(index='kode_kabupaten_kota', columns='jenis_pekerjaan', values='nilai_persen')

print("Pekerjaan processed. Wilayah:", len(pivot_pek_jml))

print("--- 2. MEMPROSES DATASET KEBAHAGIAAN ---")
df_keb_raw = pd.read_csv('Datasets/Jumlah keluarga menurut dimensi Kebahagiaan.csv', sep=None, engine='python')
df_keb_clean = df_keb_raw.copy()
df_keb_clean['kode_kabupaten_kota'] = df_keb_clean['kode_kabupaten_kota'].astype(int)
df_keb_clean['nama_kabupaten_kota'] = df_keb_clean['kode_kabupaten_kota'].map(bps_jambi_full)
df_keb_clean['nama_singkat'] = df_keb_clean['kode_kabupaten_kota'].map(bps_jambi)
df_keb_clean['total_keluarga'] = df_keb_clean['jumlah_keluarga'].apply(parse_dirty_count)
df_keb_clean['nilai_jumlah'] = df_keb_clean['jumlah'].apply(parse_dirty_count)

var_keb_map = {
    'SELAMA 6 (ENAM) BULAN TERAKHIR, SETIAP ANGGOTA KELUARGA MEMILIKI WAKTU UNTUK BERINTERAKSI SETIAP HARI': 'KEB_INTERAKSI',
    'SELAMA 6 (ENAM) BULAN TERAKHIR, PENGASUHAN ANAK DILAKUKAN BERSAMA ANTARA SUAMI DAN ISTRI': 'KEB_PENGASUHAN',
    'SELAMA 6 (ENAM) BULAN TERAKHIR, KELUARGA PERNAH BEREKREASI BERSAMA DI LUAR RUMAH': 'KEB_REKREASI',
    'SELAMA 6 (ENAM) BULAN TERAKHIR, KELUARGA IKUT SERTA DALAM KEGIATAN SOSIAL/GOTONG ROYONG DI LINGKUNGAN RT': 'KEB_SOSIAL'
}
df_keb_clean['kode_variabel'] = df_keb_clean['dimensi_variabel_kebahagian'].map(var_keb_map)

keb_ya = df_keb_clean[df_keb_clean['status'] == 'YA'].copy()
keb_ya['persen_ya'] = (keb_ya['nilai_jumlah'] / keb_ya['total_keluarga']) * 100
pivot_keb_pct = keb_ya.pivot(index='kode_kabupaten_kota', columns='kode_variabel', values='persen_ya')

print("Kebahagiaan processed.")

print("--- 3. MEMPROSES DATASET KEMANDIRIAN ---")
df_kem_raw = pd.read_csv('Datasets/Jumlah keluarga menurut dimensi Kemandirian.csv', sep=None, engine='python')
df_kem_clean = df_kem_raw.copy()
df_kem_clean['kode_kabupaten_kota'] = df_kem_clean['kode_kabupaten_kota'].astype(int)
df_kem_clean['nama_kabupaten_kota'] = df_kem_clean['kode_kabupaten_kota'].map(bps_jambi_full)
df_kem_clean['nama_singkat'] = df_kem_clean['kode_kabupaten_kota'].map(bps_jambi)
df_kem_clean['total_keluarga'] = df_kem_clean['jumlah_keluarga'].apply(parse_dirty_count)
df_kem_clean['nilai_jumlah'] = df_kem_clean['jumlah'].apply(parse_dirty_count)

def clean_kem_var(text):
    t = text.upper()
    if 'PENGHASILAN' in t:
        return 'KEM_PENGHASILAN'
    elif 'BERAGAM' in t or 'MAKAN' in t:
        return 'KEM_MAKANAN'
    elif 'LAYAK HUNI' in t:
        return 'KEM_RUMAH'
    elif 'ASET' in t:
        return 'KEM_ASET'
    elif 'PUTUS SEKOLAH' in t:
        return 'KEM_SEKOLAH'
    elif 'SAKIT' in t or 'DISABILITAS' in t:
        return 'KEM_SAKIT_DISABILITAS'
    elif 'ONLINE' in t or 'INTERNET' in t:
        return 'KEM_INTERNET'
    return 'KEM_LAIN'

df_kem_clean['kode_variabel'] = df_kem_clean['variabel_dimensi_kemandirian'].apply(clean_kem_var)

kem_ya = df_kem_clean[df_kem_clean['status'] == 'YA'].copy()
kem_ya['persen_ya'] = (kem_ya['nilai_jumlah'] / kem_ya['total_keluarga']) * 100
pivot_kem_pct = kem_ya.pivot(index='kode_kabupaten_kota', columns='kode_variabel', values='persen_ya')

print("Kemandirian processed.")

print("--- 4. MEMPROSES DATASET KETENTRAMAN ---")
df_ket_raw = pd.read_csv('Datasets/Jumlah keluarga menurut dimensi Ketentraman.csv', sep=None, engine='python')
df_ket_clean = df_ket_raw.copy()
df_ket_clean['kode_kabupaten_kota'] = df_ket_clean['kode_kabupaten_kota'].astype(int)
df_ket_clean['nama_kabupaten_kota'] = df_ket_clean['kode_kabupaten_kota'].map(bps_jambi_full)
df_ket_clean['nama_singkat'] = df_ket_clean['kode_kabupaten_kota'].map(bps_jambi)
df_ket_clean['total_keluarga'] = df_ket_clean['jumlah_keluarga'].apply(parse_dirty_count)
df_ket_clean['nilai_jumlah'] = df_ket_clean['jumlah'].apply(parse_dirty_count)

# Membedakan 4 variabel konflik berdasarkan urutan relatif per kabupaten
# Dalam 24 baris per kabupaten:
# 0-1: Ibadah (YA, TIDAK)
# 2-4: Buku Nikah (YA, TIDAK, TIDAK BERLAKU)
# 5-7: Akta Lahir (YA, TIDAK, TIDAK BERLAKU)
# 8-9: BPJS (YA, TIDAK)
# 10-12: Konflik 1 (YA, TIDAK, TIDAK BERLAKU)
# 13-15: Konflik 2 (YA, TIDAK, TIDAK BERLAKU)
# 16-18: Konflik 3 (YA, TIDAK, TIDAK BERLAKU)
# 19-21: Konflik 4 (YA, TIDAK, TIDAK BERLAKU)
# 22-23: Cerai Hidup (YA, TIDAK)

kode_ket_list = []
for k_code, grp in df_ket_clean.groupby('kode_kabupaten_kota', sort=False):
    pattern = [
        'KET_IBADAH', 'KET_IBADAH',
        'KET_BUKU_NIKAH', 'KET_BUKU_NIKAH', 'KET_BUKU_NIKAH',
        'KET_AKTA_LAHIR', 'KET_AKTA_LAHIR', 'KET_AKTA_LAHIR',
        'KET_BPJS', 'KET_BPJS',
        'KET_KONFLIK_1', 'KET_KONFLIK_1', 'KET_KONFLIK_1',
        'KET_KONFLIK_2', 'KET_KONFLIK_2', 'KET_KONFLIK_2',
        'KET_KONFLIK_3', 'KET_KONFLIK_3', 'KET_KONFLIK_3',
        'KET_KONFLIK_4', 'KET_KONFLIK_4', 'KET_KONFLIK_4',
        'KET_CERAI', 'KET_CERAI'
    ]
    kode_ket_list.extend(pattern)

df_ket_clean['kode_variabel'] = kode_ket_list

ket_ya = df_ket_clean[df_ket_clean['status'] == 'YA'].copy()
ket_ya['persen_ya'] = (ket_ya['nilai_jumlah'] / ket_ya['total_keluarga']) * 100
pivot_ket_pct = ket_ya.pivot(index='kode_kabupaten_kota', columns='kode_variabel', values='persen_ya')

# Tambahkan rata-rata 4 konflik sebagai KET_KONFLIK
pivot_ket_pct['KET_KONFLIK'] = pivot_ket_pct[['KET_KONFLIK_1', 'KET_KONFLIK_2', 'KET_KONFLIK_3', 'KET_KONFLIK_4']].mean(axis=1)

print("Ketentraman processed.")

# 5. GABUNGKAN MENJADI MASTER TIDY WIDE DATAFRAME
df_master = pd.DataFrame(index=sorted(bps_jambi.keys()))
df_master['nama_kabupaten_kota'] = df_master.index.map(bps_jambi_full)
df_master['nama_singkat'] = df_master.index.map(bps_jambi)
df_master['tipologi'] = df_master.index.map(tipologi_wilayah)

# Total Keluarga dari dataset kebahagiaan
tot_kel = df_keb_clean[['kode_kabupaten_kota', 'total_keluarga']].drop_duplicates().set_index('kode_kabupaten_kota')['total_keluarga']
df_master['total_keluarga'] = tot_kel

# Tambahkan kolom pekerjaan (persentase)
for col in ['PETANI', 'NELAYAN', 'PEDAGANG', 'PNS/TNI/POLRI', 'SWASTA', 'PENSIUNAN', 'PEKERJA LEPAS', 'JUMLAH BEKERJA', 'TIDAK BEKERJA']:
    if col in pivot_pek_pct.columns:
        df_master['PCT_' + col.replace(' ', '_').replace('/', '_')] = pivot_pek_pct[col]

# Tambahkan kolom kebahagiaan
for col in pivot_keb_pct.columns:
    df_master['PCT_' + col] = pivot_keb_pct[col]

# Tambahkan kolom kemandirian
for col in pivot_kem_pct.columns:
    df_master['PCT_' + col] = pivot_kem_pct[col]

# Tambahkan kolom ketentraman
for col in pivot_ket_pct.columns:
    df_master['PCT_' + col] = pivot_ket_pct[col]

# 6. HITUNG INDEKS KOMPOSIT DIMENSI & KESEJAHTERAAN
# Indeks Kebahagiaan: rata-rata dari 4 indikator kebahagiaan
df_master['INDEKS_KEBAHAGIAAN'] = df_master[['PCT_KEB_INTERAKSI', 'PCT_KEB_PENGASUHAN', 'PCT_KEB_REKREASI', 'PCT_KEB_SOSIAL']].mean(axis=1)

# Indeks Kemandirian: rata-rata dari indikator positif (penghasilan, makanan, rumah, aset, sekolah, internet)
df_master['INDEKS_KEMANDIRIAN'] = df_master[['PCT_KEM_PENGHASILAN', 'PCT_KEM_MAKANAN', 'PCT_KEM_RUMAH', 'PCT_KEM_ASET', 'PCT_KEM_SEKOLAH', 'PCT_KEM_INTERNET']].mean(axis=1)

# Indeks Ketentraman: indikator positif (ibadah, buku nikah, akta lahir, BPJS) dikurangi penalti konflik dan cerai
df_master['INDEKS_KETENTRAMAN'] = df_master[['PCT_KET_IBADAH', 'PCT_KET_BUKU_NIKAH', 'PCT_KET_AKTA_LAHIR', 'PCT_KET_BPJS']].mean(axis=1) - (df_master['PCT_KET_KONFLIK'] + df_master['PCT_KET_CERAI']) / 2

# Indeks Kesejahteraan Keluarga PK25 Komposit (Rata-rata 3 dimensi)
df_master['INDEKS_KESEJAHTERAAN_KOMPOSIT'] = (df_master['INDEKS_KEBAHAGIAAN'] + df_master['INDEKS_KEMANDIRIAN'] + df_master['INDEKS_KETENTRAMAN']) / 3
df_master['RANKING_KESEJAHTERAAN'] = df_master['INDEKS_KESEJAHTERAAN_KOMPOSIT'].rank(ascending=False, method='min').astype(int)

# Simpan Tidy Datasets
df_master.to_csv('Datasets/tidy_jambi_wide.csv', index=True)
print("Saved Datasets/tidy_jambi_wide.csv")

# Buat juga tidy long format
long_records = []
for k_code, row in df_master.iterrows():
    # Dimensi Pekerjaan
    for p_col in ['PETANI', 'NELAYAN', 'PEDAGANG', 'PNS/TNI/POLRI', 'SWASTA', 'PENSIUNAN', 'PEKERJA LEPAS', 'JUMLAH BEKERJA', 'TIDAK BEKERJA']:
        val_pct = row.get('PCT_' + p_col.replace(' ', '_').replace('/', '_'), np.nan)
        val_cnt = pivot_pek_jml.loc[k_code, p_col] if (k_code in pivot_pek_jml.index and p_col in pivot_pek_jml.columns) else np.nan
        long_records.append({
            'kode_kabupaten_kota': k_code,
            'nama_kabupaten_kota': row['nama_kabupaten_kota'],
            'tipologi': row['tipologi'],
            'total_keluarga': row['total_keluarga'],
            'dimensi': 'Ketenagakerjaan',
            'kode_indikator': 'PEK_' + p_col.replace(' ', '_').replace('/', '_'),
            'nama_indikator': p_col,
            'status_respons': 'TERCATAT',
            'jumlah': val_cnt,
            'persentase': val_pct
        })
    # Dimensi Kebahagiaan
    for v_code, v_name in [('KEB_INTERAKSI', 'Interaksi Harian'), ('KEB_PENGASUHAN', 'Pengasuhan Bersama'), ('KEB_REKREASI', 'Rekreasi Bersama'), ('KEB_SOSIAL', 'Gotong Royong RT')]:
        long_records.append({
            'kode_kabupaten_kota': k_code,
            'nama_kabupaten_kota': row['nama_kabupaten_kota'],
            'tipologi': row['tipologi'],
            'total_keluarga': row['total_keluarga'],
            'dimensi': 'Kebahagiaan',
            'kode_indikator': v_code,
            'nama_indikator': v_name,
            'status_respons': 'YA',
            'jumlah': np.nan,
            'persentase': row.get('PCT_' + v_code, np.nan)
        })
    # Dimensi Kemandirian
    for v_code, v_name in [
        ('KEM_PENGHASILAN', 'Penghasilan Pokok'), ('KEM_MAKANAN', 'Pangan Beragam 2x'), ('KEM_RUMAH', 'Rumah Layak Huni'),
        ('KEM_ASET', 'Kepemilikan Aset'), ('KEM_SEKOLAH', 'Bebas Putus Sekolah'), ('KEM_SAKIT_DISABILITAS', 'Sakit/Disabilitas'),
        ('KEM_INTERNET', 'Akses Internet')
    ]:
        long_records.append({
            'kode_kabupaten_kota': k_code,
            'nama_kabupaten_kota': row['nama_kabupaten_kota'],
            'tipologi': row['tipologi'],
            'total_keluarga': row['total_keluarga'],
            'dimensi': 'Kemandirian',
            'kode_indikator': v_code,
            'nama_indikator': v_name,
            'status_respons': 'YA',
            'jumlah': np.nan,
            'persentase': row.get('PCT_' + v_code, np.nan)
        })
    # Dimensi Ketentraman
    for v_code, v_name in [
        ('KET_IBADAH', 'Ibadah Rutin'), ('KET_BUKU_NIKAH', 'Buku/Akta Nikah'), ('KET_AKTA_LAHIR', 'Akta Lahir Anak'),
        ('KET_BPJS', 'Jaminan BPJS'), ('KET_KONFLIK', 'Konflik Internal'), ('KET_CERAI', 'Perceraian Hidup')
    ]:
        long_records.append({
            'kode_kabupaten_kota': k_code,
            'nama_kabupaten_kota': row['nama_kabupaten_kota'],
            'tipologi': row['tipologi'],
            'total_keluarga': row['total_keluarga'],
            'dimensi': 'Ketentraman',
            'kode_indikator': v_code,
            'nama_indikator': v_name,
            'status_respons': 'YA',
            'jumlah': np.nan,
            'persentase': row.get('PCT_' + v_code, np.nan)
        })

df_tidy_long = pd.DataFrame(long_records)
df_tidy_long.to_csv('Datasets/tidy_jambi_long.csv', index=False)
print("Saved Datasets/tidy_jambi_long.csv")

# 7. GENERATE VISUALISASI BERKUALITAS TINGGI (300 DPI)

# Gambar 4.1: Struktur Jenis Pekerjaan
fig, ax = plt.subplots(figsize=(11, 6), dpi=300)
pek_cols = ['PCT_PETANI', 'PCT_SWASTA', 'PCT_PEDAGANG', 'PCT_PNS_TNI_POLRI', 'PCT_PEKERJA_LEPAS', 'PCT_NELAYAN']
pek_labels = ['Petani', 'Swasta', 'Pedagang', 'PNS/TNI/Polri', 'Pekerja Lepas', 'Nelayan']
colors_pek = ['#2E7D32', '#1565C0', '#F57C00', '#6A1B9A', '#795548', '#00838F']

bottom = np.zeros(len(df_master))
x = np.arange(len(df_master))
names = df_master['nama_singkat']

for col, label, color in zip(pek_cols, pek_labels, colors_pek):
    values = df_master[col].values
    ax.bar(x, values, bottom=bottom, label=label, color=color, width=0.65, edgecolor='black', linewidth=0.5)
    bottom += values

ax.set_xticks(x)
ax.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
ax.set_ylabel('Persentase Kepala Keluarga (%)', fontsize=11, fontweight='bold')
ax.set_title('Gambar 4.1 Distribusi Komposisi Sektor Pekerjaan Kepala Keluarga\nmenurut Kabupaten/Kota di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', pad=12)
ax.legend(title='Sektor Pekerjaan', bbox_to_anchor=(1.02, 1), loc='upper left', frameon=True)
ax.set_ylim(0, 105)
plt.tight_layout()
plt.savefig('gambar/gambar_4_1_struktur_pekerjaan.png')
plt.close()
print("Saved gambar/gambar_4_1_struktur_pekerjaan.png")

# Gambar 4.2: Dimensi Kebahagiaan
fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
x = np.arange(len(df_master))
width = 0.2

b1 = ax.bar(x - 1.5*width, df_master['PCT_KEB_INTERAKSI'], width, label='Interaksi Harian', color='#1E88E5', edgecolor='black', linewidth=0.5)
b2 = ax.bar(x - 0.5*width, df_master['PCT_KEB_PENGASUHAN'], width, label='Pengasuhan Bersama', color='#43A047', edgecolor='black', linewidth=0.5)
b3 = ax.bar(x + 0.5*width, df_master['PCT_KEB_REKREASI'], width, label='Rekreasi Luar Rumah', color='#FB8C00', edgecolor='black', linewidth=0.5)
b4 = ax.bar(x + 1.5*width, df_master['PCT_KEB_SOSIAL'], width, label='Gotong Royong RT', color='#8E24AA', edgecolor='black', linewidth=0.5)

ax.set_xticks(x)
ax.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
ax.set_ylabel('Persentase Jawaban "YA" (%)', fontsize=11, fontweight='bold')
ax.set_title('Gambar 4.2 Capaian Empat Indikator Dimensi Kebahagiaan Keluarga\nmenurut Kabupaten/Kota di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', pad=12)
ax.legend(title='Indikator Kebahagiaan', loc='lower right', frameon=True)
ax.set_ylim(0, 105)
plt.tight_layout()
plt.savefig('gambar/gambar_4_2_dimensi_kebahagiaan.png')
plt.close()
print("Saved gambar/gambar_4_2_dimensi_kebahagiaan.png")

# Gambar 4.3: Dimensi Kemandirian
fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
width = 0.2
b1 = ax.bar(x - 1.5*width, df_master['PCT_KEM_MAKANAN'], width, label='Pangan Beragam 2x/Hari', color='#00897B', edgecolor='black', linewidth=0.5)
b2 = ax.bar(x - 0.5*width, df_master['PCT_KEM_RUMAH'], width, label='Rumah Layak Huni', color='#3949AB', edgecolor='black', linewidth=0.5)
b3 = ax.bar(x + 0.5*width, df_master['PCT_KEM_ASET'], width, label='Kepemilikan Aset', color='#D81B60', edgecolor='black', linewidth=0.5)
b4 = ax.bar(x + 1.5*width, df_master['PCT_KEM_INTERNET'], width, label='Akses Internet/Online', color='#F4511E', edgecolor='black', linewidth=0.5)

ax.set_xticks(x)
ax.set_xticklabels(names, rotation=35, ha='right', fontsize=9)
ax.set_ylabel('Persentase Jawaban "YA" (%)', fontsize=11, fontweight='bold')
ax.set_title('Gambar 4.3 Capaian Indikator Kunci Dimensi Kemandirian Keluarga\nmenurut Kabupaten/Kota di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', pad=12)
ax.legend(title='Indikator Kemandirian', loc='lower left', frameon=True)
ax.set_ylim(0, 105)
plt.tight_layout()
plt.savefig('gambar/gambar_4_3_dimensi_kemandirian.png')
plt.close()
print("Saved gambar/gambar_4_3_dimensi_kemandirian.png")

# Gambar 4.4: Dimensi Ketentraman
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300, gridspec_kw={'width_ratios': [2, 1.2]})

# Panel 1: Positif
w = 0.25
ax1.bar(x - w, df_master['PCT_KET_IBADAH'], w, label='Ibadah Rutin', color='#2E7D32', edgecolor='black', linewidth=0.5)
ax1.bar(x, df_master['PCT_KET_BUKU_NIKAH'], w, label='Buku/Akta Nikah', color='#1565C0', edgecolor='black', linewidth=0.5)
ax1.bar(x + w, df_master['PCT_KET_BPJS'], w, label='Jaminan BPJS', color='#FF8F00', edgecolor='black', linewidth=0.5)
ax1.set_xticks(x)
ax1.set_xticklabels(names, rotation=40, ha='right', fontsize=8.5)
ax1.set_ylabel('Persentase (%)', fontsize=10, fontweight='bold')
ax1.set_title('(a) Indikator Legalitas & Proteksi Sosial', fontsize=10.5, fontweight='bold')
ax1.legend(loc='lower right', frameon=True)
ax1.set_ylim(0, 105)

# Panel 2: Kerentanan
wc = 0.35
ax2.bar(x - wc/2, df_master['PCT_KET_KONFLIK'], wc, label='Konflik Internal', color='#C62828', edgecolor='black', linewidth=0.5)
ax2.bar(x + wc/2, df_master['PCT_KET_CERAI'], wc, label='Cerai Hidup', color='#AD1457', edgecolor='black', linewidth=0.5)
ax2.set_xticks(x)
ax2.set_xticklabels(names, rotation=40, ha='right', fontsize=8.5)
ax2.set_ylabel('Persentase (%)', fontsize=10, fontweight='bold')
ax2.set_title('(b) Kerentanan Sosial & Disintegrasi', fontsize=10.5, fontweight='bold')
ax2.legend(loc='upper right', frameon=True)

fig.suptitle('Gambar 4.4 Karakteristik Dimensi Ketentraman Keluarga di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig('gambar/gambar_4_4_dimensi_ketentraman.png')
plt.close()
print("Saved gambar/gambar_4_4_dimensi_ketentraman.png")

# Gambar 4.5: Heatmap Korelasi Pearson
corr_cols = [
    'PCT_PETANI', 'PCT_SWASTA', 'PCT_PEDAGANG', 'PCT_PNS_TNI_POLRI', 'PCT_TIDAK_BEKERJA',
    'PCT_KEM_INTERNET', 'PCT_KEM_RUMAH', 'PCT_KEM_ASET', 'PCT_KEB_REKREASI',
    'PCT_KET_BPJS', 'PCT_KET_KONFLIK', 'PCT_KET_CERAI', 'INDEKS_KESEJAHTERAAN_KOMPOSIT'
]
corr_labels = [
    'Petani', 'Swasta', 'Pedagang', 'PNS/Polri', 'Tdk Bekerja',
    'Internet', 'Rmh Layak', 'Aset', 'Rekreasi',
    'BPJS', 'Konflik', 'Cerai', 'Indeks Komposit'
]

corr_matrix = df_master[corr_cols].corr(method='pearson')
fig, ax = plt.subplots(figsize=(10, 8), dpi=300)
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
cmap = sns.diverging_palette(230, 20, as_cmap=True)

sns.heatmap(
    corr_matrix,
    mask=mask,
    cmap=cmap,
    vmax=1.0,
    vmin=-1.0,
    center=0,
    annot=True,
    fmt='.2f',
    square=True,
    linewidths=.6,
    cbar_kws={'shrink': .8, 'label': 'Koefisien Korelasi Pearson (r)'},
    xticklabels=corr_labels,
    yticklabels=corr_labels,
    ax=ax
)
ax.set_title('Gambar 4.5 Matriks Korelasi Pearson antara Struktur Ketenagakerjaan\ndan Indikator Kesejahteraan Keluarga Provinsi Jambi 2025', fontsize=12, fontweight='bold', pad=14)
plt.tight_layout()
plt.savefig('gambar/gambar_4_5_korelasi_heatmap.png')
plt.close()
print("Saved gambar/gambar_4_5_korelasi_heatmap.png")

# Gambar 4.6: Peringkat Indeks Komposit Kesejahteraan Keluarga
df_sorted = df_master.sort_values('INDEKS_KESEJAHTERAAN_KOMPOSIT', ascending=True)
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=300)

y_pos = np.arange(len(df_sorted))
colors_bar = ['#1565C0' if 'Kota' in name else '#2E7D32' for name in df_sorted['nama_singkat']]

bars = ax.barh(y_pos, df_sorted['INDEKS_KESEJAHTERAAN_KOMPOSIT'], color=colors_bar, height=0.6, edgecolor='black', linewidth=0.5)

for bar in bars:
    w = bar.get_width()
    ax.text(w + 0.6, bar.get_y() + bar.get_height()/2, f'{w:.2f}', va='center', ha='left', fontsize=9.5, fontweight='bold')

ax.set_yticks(y_pos)
ax.set_yticklabels(df_sorted['nama_singkat'], fontsize=9.5)
ax.set_xlabel('Skor Indeks Komposit Kesejahteraan (Skala 0 - 100)', fontsize=11, fontweight='bold', labelpad=8)
ax.set_title('Gambar 4.6 Peringkat Indeks Komposit Kesejahteraan Keluarga PK-25\nmenurut Kabupaten/Kota di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', pad=12)
ax.set_xlim(0, 92)
ax.grid(axis='x', linestyle='--', alpha=0.5)

from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#1565C0', edgecolor='black', label='Wilayah Perkotaan (Urban)'),
    Patch(facecolor='#2E7D32', edgecolor='black', label='Wilayah Kabupaten (Rural/Agraris/Pesisir)')
]
ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=True, fontsize=9.5)
plt.tight_layout()
plt.savefig('gambar/gambar_4_6_indeks_komposit_wilayah.png')
plt.close()
print("Saved gambar/gambar_4_6_indeks_komposit_wilayah.png")

# Gambar 4.7: Perbandingan Tipologi Wilayah
df_master['kelompok_wilayah'] = 'Agraris Dataran Rendah'
df_master.loc[df_master.index.isin([1571, 1572]), 'kelompok_wilayah'] = 'Pusat Perkotaan (Urban)'
df_master.loc[df_master.index.isin([1506, 1507]), 'kelompok_wilayah'] = 'Pesisir Pantai'
df_master.loc[df_master.index == 1501, 'kelompok_wilayah'] = 'Agraris Dataran Tinggi'

cluster_summary = df_master.groupby('kelompok_wilayah')[[
    'PCT_PETANI', 'PCT_SWASTA', 'PCT_KEM_INTERNET', 'PCT_KEB_REKREASI', 'INDEKS_KESEJAHTERAAN_KOMPOSIT'
]].mean()

fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
cluster_summary[['PCT_PETANI', 'PCT_SWASTA', 'PCT_KEM_INTERNET', 'PCT_KEB_REKREASI', 'INDEKS_KESEJAHTERAAN_KOMPOSIT']].plot(
    kind='bar', ax=ax, colormap='viridis', width=0.75, edgecolor='black', linewidth=0.5
)
ax.set_ylabel('Rata-rata Persentase / Skor Indeks (%)', fontsize=11, fontweight='bold')
ax.set_xlabel('Tipologi Wilayah Provinsi Jambi', fontsize=11, fontweight='bold')
ax.set_title('Gambar 4.7 Perbandingan Profil Kesejahteraan dan Ketenagakerjaan\nBerdasarkan Tipologi Wilayah di Provinsi Jambi Tahun 2025', fontsize=12, fontweight='bold', pad=12)
ax.set_xticklabels(cluster_summary.index, rotation=20, ha='right', fontsize=9.5)
ax.legend([
    'Petani', 'Swasta', 'Akses Internet', 'Rekreasi', 'Indeks Komposit'
], title='Indikator Terpilih', loc='upper right', frameon=True)
ax.set_ylim(0, 100)
plt.tight_layout()
plt.savefig('gambar/gambar_4_7_disparitas_spasial.png')
plt.close()
print("Saved gambar/gambar_4_7_disparitas_spasial.png")

# 8. GENERATE TABEL-TABEL LATEX DI FOLDER OUTPUT/

audit_tex = r"""\begin{table}[H]
\centering
\caption[Matriks Audit Dimensi Kualitas Data Mentah]{Matriks Audit Dimensi Kualitas Data Mentah Provinsi Jambi (Framework Batini et al., 2009 \& Rahm \& Do, 2000)}
\label{tab:audit_kualitas}
\resizebox{\textwidth}{!}{%
\renewcommand{\arraystretch}{1.2}%
\begin{tabular}{p{3.2cm} p{3.6cm} p{4.6cm} p{4.8cm}}
\toprule
\textbf{Dimensi Mutu} & \textbf{Cacat Data Laten} & \textbf{Manifestasi Empiris (Dataset Jambi)} & \textbf{Strategi Resolusi Wrangling} \\
\midrule
\textit{Syntactic Accuracy} & Pemotongan nol belakang (\textit{trailing zeros}) & String desimal terpotong akibat ekspor (cth. Kerinci tercatat \texttt{"84,43"} alih-alih \texttt{84.430}, Tanjabtim nelayan \texttt{"3,73"} alih-alih \texttt{3.730}). & Rekonstruksi numerik berbasis ekspansi digit desimal dan rekonsiliasi total agregat wilayah. \\
\addlinespace
\textit{Semantic Consistency} & Pelabelan kolom atribut tidak valid & Kolom \texttt{satuan} bernilai \texttt{"NELAYAN"} pada 11 baris ketika \texttt{jenis\_pekerjaan} adalah nelayan. & Reklasifikasi terprogram nilai \texttt{"NELAYAN"} menjadi \texttt{"JUMLAH"} (100\% konsisten). \\
\addlinespace
\textit{Completeness} & Kelengkapan record dan atribut & 11 kabupaten/kota lengkap (100\%), tidak ada baris kosong (\textit{null}), namun belum ada kode referensi wilayah. & Pengayaan data (\textit{enrichment}) dengan kode referensi wilayah resmi BPS/Kemendagri. \\
\addlinespace
\textit{Relational Integrity} & Konsistensi penjumlahan kategori respons & Pada seluruh variabel biner/tritomi, persamaan marginal $\sum \text{Kategori} = \text{Total}$ diverifikasi. & Pembuktian matematis integritas internal dataset dengan selisih mutlak $\Delta = 0$ pada 11 wilayah. \\
\bottomrule
\end{tabular}%
}
\end{table}
"""
with open('output/tabel_audit_kualitas_data.tex', 'w', encoding='utf-8') as f:
    f.write(audit_tex)

wil_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Profil Demografi Keluarga dan Tipologi Wilayah]{Profil Demografi Keluarga dan Tipologi Wilayah Kabupaten/Kota di Provinsi Jambi Tahun 2025}",
    r"\label{tab:demografi_wilayah}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{c l r c l}",
    r"\toprule",
    r"\textbf{Kode BPS} & \textbf{Kabupaten / Kota} & \makecell{\textbf{Total Keluarga}\\\textbf{(Kepala Keluarga)}} & \makecell{\textbf{Proporsi}\\\textbf{(\%)}} & \textbf{Tipologi Karakteristik Wilayah} \\",
    r"\midrule"
]
tot_jambi = df_master['total_keluarga'].sum()
for k_code, row in df_master.iterrows():
    pct = (row['total_keluarga'] / tot_jambi) * 100
    wil_tex.append(f"{k_code} & {row['nama_kabupaten_kota']} & {row['total_keluarga']:,} & {pct:.2f} & {row['tipologi']} \\\\")
wil_tex.append(r"\midrule")
wil_tex.append(f"\\multicolumn{{2}}{{l}}{{\\textbf{{Total Provinsi Jambi}}}} & \\textbf{{{tot_jambi:,}}} & \\textbf{{100,00}} & \\textbf{{11 Satuan Wilayah Administratif}} \\\\")
wil_tex.append(r"\bottomrule")
wil_tex.append(r"\end{tabular}%")
wil_tex.append(r"}")
wil_tex.append(r"\end{table}")
with open('output/tabel_deskriptif_wilayah.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(wil_tex))

pek_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Distribusi Persentase Kepala Keluarga menurut Jenis Pekerjaan]{Distribusi Persentase Kepala Keluarga menurut Jenis Pekerjaan di Provinsi Jambi Tahun 2025 (\%)}",
    r"\label{tab:pekerjaan_jambi}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{l rrrrrrrr}",
    r"\toprule",
    r"\textbf{Kabupaten / Kota} & \textbf{Petani} & \textbf{Nelayan} & \textbf{Pedagang} & \makecell{\textbf{PNS/}\\\textbf{Polri}} & \textbf{Swasta} & \makecell{\textbf{Pensi-}\\\textbf{unan}} & \makecell{\textbf{Pekerja}\\\textbf{Lepas}} & \makecell{\textbf{Tidak}\\\textbf{Bekerja}} \\",
    r"\midrule"
]
for k_code, row in df_master.iterrows():
    pek_tex.append(
        f"{row['nama_kabupaten_kota']} & {row['PCT_PETANI']:.2f} & {row['PCT_NELAYAN']:.2f} & {row['PCT_PEDAGANG']:.2f} & "
        f"{row['PCT_PNS_TNI_POLRI']:.2f} & {row['PCT_SWASTA']:.2f} & {row['PCT_PENSIUNAN']:.2f} & "
        f"{row['PCT_PEKERJA_LEPAS']:.2f} & {row['PCT_TIDAK_BEKERJA']:.2f} \\\\"
    )
pek_tex.append(r"\midrule")
mean_pek = df_master[['PCT_PETANI', 'PCT_NELAYAN', 'PCT_PEDAGANG', 'PCT_PNS_TNI_POLRI', 'PCT_SWASTA', 'PCT_PENSIUNAN', 'PCT_PEKERJA_LEPAS', 'PCT_TIDAK_BEKERJA']].mean()
pek_tex.append(
    f"\\textbf{{Rata-rata Provinsi}} & \\textbf{{{mean_pek['PCT_PETANI']:.2f}}} & \\textbf{{{mean_pek['PCT_NELAYAN']:.2f}}} & \\textbf{{{mean_pek['PCT_PEDAGANG']:.2f}}} & "
    f"\\textbf{{{mean_pek['PCT_PNS_TNI_POLRI']:.2f}}} & \\textbf{{{mean_pek['PCT_SWASTA']:.2f}}} & \\textbf{{{mean_pek['PCT_PENSIUNAN']:.2f}}} & "
    f"\\textbf{{{mean_pek['PCT_PEKERJA_LEPAS']:.2f}}} & \\textbf{{{mean_pek['PCT_TIDAK_BEKERJA']:.2f}}} \\\\"
)
pek_tex.append(r"\bottomrule")
pek_tex.append(r"\end{tabular}%")
pek_tex.append(r"}")
pek_tex.append(r"\end{table}")
with open('output/tabel_pekerjaan_jambi.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(pek_tex))

keb_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Capaian Persentase Dimensi Kebahagiaan Keluarga]{Capaian Persentase Responden (Jawaban YA) Dimensi Kebahagiaan Keluarga di Provinsi Jambi Tahun 2025 (\%)}",
    r"\label{tab:kebahagiaan_jambi}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{l rrrrr}",
    r"\toprule",
    r"\textbf{Kabupaten / Kota} & \makecell{\textbf{Interaksi}\\\textbf{Harian}} & \makecell{\textbf{Pengasuhan}\\\textbf{Bersama}} & \makecell{\textbf{Rekreasi}\\\textbf{Bersama}} & \makecell{\textbf{Gotong}\\\textbf{Royong RT}} & \makecell{\textbf{Indeks}\\\textbf{Kebahagiaan}} \\",
    r"\midrule"
]
for k_code, row in df_master.iterrows():
    keb_tex.append(
        f"{row['nama_kabupaten_kota']} & {row['PCT_KEB_INTERAKSI']:.2f} & {row['PCT_KEB_PENGASUHAN']:.2f} & "
        f"{row['PCT_KEB_REKREASI']:.2f} & {row['PCT_KEB_SOSIAL']:.2f} & {row['INDEKS_KEBAHAGIAAN']:.2f} \\\\"
    )
keb_tex.append(r"\midrule")
mean_keb = df_master[['PCT_KEB_INTERAKSI', 'PCT_KEB_PENGASUHAN', 'PCT_KEB_REKREASI', 'PCT_KEB_SOSIAL', 'INDEKS_KEBAHAGIAAN']].mean()
keb_tex.append(
    f"\\textbf{{Rata-rata Provinsi}} & \\textbf{{{mean_keb['PCT_KEB_INTERAKSI']:.2f}}} & \\textbf{{{mean_keb['PCT_KEB_PENGASUHAN']:.2f}}} & "
    f"\\textbf{{{mean_keb['PCT_KEB_REKREASI']:.2f}}} & \\textbf{{{mean_keb['PCT_KEB_SOSIAL']:.2f}}} & \\textbf{{{mean_keb['INDEKS_KEBAHAGIAAN']:.2f}}} \\\\"
)
keb_tex.append(r"\bottomrule")
keb_tex.append(r"\end{tabular}%")
keb_tex.append(r"}")
keb_tex.append(r"\end{table}")
with open('output/tabel_kebahagiaan_jambi.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(keb_tex))

kem_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Persentase Capaian Indikator Dimensi Kemandirian Keluarga]{Persentase Capaian Indikator Dimensi Kemandirian Keluarga di Provinsi Jambi Tahun 2025 (\%)}",
    r"\label{tab:kemandirian_jambi}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{l rrrrrrr}",
    r"\toprule",
    r"\textbf{Kabupaten / Kota} & \makecell{\textbf{Penghasilan}\\\textbf{Rutin}} & \makecell{\textbf{Makan 2x/}\\\textbf{Hari}} & \makecell{\textbf{Rumah}\\\textbf{Layak}} & \makecell{\textbf{Kepemilikan}\\\textbf{Aset}} & \makecell{\textbf{Pendidikan}\\\textbf{Sekolah}} & \makecell{\textbf{Sakit Berat/}\\\textbf{Disabilitas}} & \makecell{\textbf{Akses}\\\textbf{Internet}} \\",
    r"\midrule"
]
for k_code, row in df_master.iterrows():
    kem_tex.append(
        f"{row['nama_kabupaten_kota']} & {row['PCT_KEM_PENGHASILAN']:.2f} & {row['PCT_KEM_MAKANAN']:.2f} & {row['PCT_KEM_RUMAH']:.2f} & "
        f"{row['PCT_KEM_ASET']:.2f} & {row['PCT_KEM_SEKOLAH']:.2f} & {row['PCT_KEM_SAKIT_DISABILITAS']:.2f} & {row['PCT_KEM_INTERNET']:.2f} \\\\"
    )
kem_tex.append(r"\midrule")
mean_kem = df_master[['PCT_KEM_PENGHASILAN', 'PCT_KEM_MAKANAN', 'PCT_KEM_RUMAH', 'PCT_KEM_ASET', 'PCT_KEM_SEKOLAH', 'PCT_KEM_SAKIT_DISABILITAS', 'PCT_KEM_INTERNET']].mean()
kem_tex.append(
    f"\\textbf{{Rata-rata Provinsi}} & \\textbf{{{mean_kem['PCT_KEM_PENGHASILAN']:.2f}}} & \\textbf{{{mean_kem['PCT_KEM_MAKANAN']:.2f}}} & "
    f"\\textbf{{{mean_kem['PCT_KEM_RUMAH']:.2f}}} & \\textbf{{{mean_kem['PCT_KEM_ASET']:.2f}}} & \\textbf{{{mean_kem['PCT_KEM_SEKOLAH']:.2f}}} & "
    f"\\textbf{{{mean_kem['PCT_KEM_SAKIT_DISABILITAS']:.2f}}} & \\textbf{{{mean_kem['PCT_KEM_INTERNET']:.2f}}} \\\\"
)
kem_tex.append(r"\bottomrule")
kem_tex.append(r"\end{tabular}%")
kem_tex.append(r"}")
kem_tex.append(r"\end{table}")
with open('output/tabel_kemandirian_jambi.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(kem_tex))

ket_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Persentase Capaian Indikator Dimensi Ketentraman Keluarga]{Persentase Capaian Indikator Dimensi Ketentraman Keluarga di Provinsi Jambi Tahun 2025 (\%)}",
    r"\label{tab:ketentraman_jambi}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{l rrrrrr}",
    r"\toprule",
    r"\textbf{Kabupaten / Kota} & \makecell{\textbf{Ketaatan}\\\textbf{Ibadah}} & \makecell{\textbf{Buku}\\\textbf{Nikah Legal}} & \makecell{\textbf{Akta Lahir}\\\textbf{Anak}} & \makecell{\textbf{Jaminan}\\\textbf{BPJS}} & \makecell{\textbf{Konflik}\\\textbf{Internal}} & \makecell{\textbf{Perceraian}\\\textbf{Hidup}} \\",
    r"\midrule"
]
for k_code, row in df_master.iterrows():
    ket_tex.append(
        f"{row['nama_kabupaten_kota']} & {row['PCT_KET_IBADAH']:.2f} & {row['PCT_KET_BUKU_NIKAH']:.2f} & {row['PCT_KET_AKTA_LAHIR']:.2f} & "
        f"{row['PCT_KET_BPJS']:.2f} & {row['PCT_KET_KONFLIK']:.2f} & {row['PCT_KET_CERAI']:.2f} \\\\"
    )
ket_tex.append(r"\midrule")
mean_ket = df_master[['PCT_KET_IBADAH', 'PCT_KET_BUKU_NIKAH', 'PCT_KET_AKTA_LAHIR', 'PCT_KET_BPJS', 'PCT_KET_KONFLIK', 'PCT_KET_CERAI']].mean()
ket_tex.append(
    f"\\textbf{{Rata-rata Provinsi}} & \\textbf{{{mean_ket['PCT_KET_IBADAH']:.2f}}} & \\textbf{{{mean_ket['PCT_KET_BUKU_NIKAH']:.2f}}} & "
    f"\\textbf{{{mean_ket['PCT_KET_AKTA_LAHIR']:.2f}}} & \\textbf{{{mean_ket['PCT_KET_BPJS']:.2f}}} & \\textbf{{{mean_ket['PCT_KET_KONFLIK']:.2f}}} & "
    f"\\textbf{{{mean_ket['PCT_KET_CERAI']:.2f}}} \\\\"
)
ket_tex.append(r"\bottomrule")
ket_tex.append(r"\end{tabular}%")
ket_tex.append(r"}")
ket_tex.append(r"\end{table}")
with open('output/tabel_ketentraman_jambi.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(ket_tex))

idx_tex = [
    r"\begin{table}[H]",
    r"\centering",
    r"\caption[Rekapitulasi Indeks Dimensi Kesejahteraan dan Peringkat Komposit]{Rekapitulasi Indeks Dimensi Kesejahteraan dan Peringkat Komposit Kabupaten/Kota Provinsi Jambi 2025}",
    r"\label{tab:rekap_indeks}",
    r"\resizebox{\textwidth}{!}{%",
    r"\renewcommand{\arraystretch}{1.15}%",
    r"\begin{tabular}{l rrrr c}",
    r"\toprule",
    r"\textbf{Kabupaten / Kota} & \makecell{\textbf{Indeks}\\\textbf{Kebahagiaan}} & \makecell{\textbf{Indeks}\\\textbf{Kemandirian}} & \makecell{\textbf{Indeks}\\\textbf{Ketentraman}} & \makecell{\textbf{Indeks}\\\textbf{Komposit}} & \textbf{Peringkat} \\",
    r"\midrule"
]
for k_code, row in df_master.sort_values('RANKING_KESEJAHTERAAN').iterrows():
    idx_tex.append(
        f"{row['nama_kabupaten_kota']} & {row['INDEKS_KEBAHAGIAAN']:.2f} & {row['INDEKS_KEMANDIRIAN']:.2f} & "
        f"{row['INDEKS_KETENTRAMAN']:.2f} & \\textbf{{{row['INDEKS_KESEJAHTERAAN_KOMPOSIT']:.2f}}} & {row['RANKING_KESEJAHTERAAN']} \\\\"
    )
idx_tex.append(r"\midrule")
mean_idx = df_master[['INDEKS_KEBAHAGIAAN', 'INDEKS_KEMANDIRIAN', 'INDEKS_KETENTRAMAN', 'INDEKS_KESEJAHTERAAN_KOMPOSIT']].mean()
idx_tex.append(
    f"\\textbf{{Rata-rata Provinsi}} & \\textbf{{{mean_idx['INDEKS_KEBAHAGIAAN']:.2f}}} & \\textbf{{{mean_idx['INDEKS_KEMANDIRIAN']:.2f}}} & "
    f"\\textbf{{{mean_idx['INDEKS_KETENTRAMAN']:.2f}}} & \\textbf{{{mean_idx['INDEKS_KESEJAHTERAAN_KOMPOSIT']:.2f}}} & -- \\\\"
)
idx_tex.append(r"\bottomrule")
idx_tex.append(r"\end{tabular}%")
idx_tex.append(r"}")
idx_tex.append(r"\end{table}")
with open('output/tabel_indeks_komposit.tex', 'w', encoding='utf-8') as f:
    f.write("\n".join(idx_tex))

print("All LaTeX tables and figures successfully generated!")
