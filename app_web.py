"""
Galaksi Kata versi web - Kamus dengan Algoritma Trie (Prefix Tree Search)
Jalankan:  streamlit run app_web.py
"""
import base64
import html
import math
import random
import streamlit as st

st.set_page_config(page_title="Galaksi Kata - Kamus Trie", page_icon="🪐", layout="wide")

# ==================================================================
# BAGIAN 1: ALGORITMA TRIE (PREFIX TREE SEARCH)
# ==================================================================
class TrieNode:
    """Satu simpul (node) pada Trie. Setiap node mewakili satu huruf."""

    def __init__(self):
        self.children = {}        # huruf -> TrieNode
        self.is_end = False       # True jika sebuah kata berakhir di node ini
        self.meaning = ""         # arti kata (hanya dipakai jika is_end)


class Trie:
    def __init__(self):
        self.root = TrieNode()    # akar, tidak menyimpan huruf

    # ---------- ALGORITMA 1: INSERT, O(L) ----------
    def insert(self, word, meaning):
        node = self.root
        for char in word:
            if char not in node.children:      # huruf belum ada: buat node
                node.children[char] = TrieNode()
            node = node.children[char]         # turun satu tingkat
        node.is_end = True                     # tandai akhir kata
        node.meaning = meaning

    # ---------- Fungsi bantu: telusuri node mengikuti huruf, O(L) ----------
    def _find_node(self, text):
        node = self.root
        for char in text:
            if char not in node.children:
                return None                    # jalur terputus
            node = node.children[char]
        return node

    # ---------- ALGORITMA 2: SEARCH (kata persis), O(L) ----------
    def search(self, word):
        node = self._find_node(word)
        if node is not None and node.is_end:
            return node.meaning
        return None

    # ---------- ALGORITMA 3: PREFIX SEARCH (inti autocomplete) ----------
    def starts_with(self, prefix):
        node = self._find_node(prefix)         # 1) jalan ke ujung prefix
        results = []
        if node is not None:
            self._dfs(node, prefix, results)   # 2) kumpulkan semua turunannya
        return results

    def _dfs(self, node, current, results):
        """Depth-First Search (rekursif), urut abjad."""
        if node.is_end:
            results.append(current)
        for char in sorted(node.children):
            self._dfs(node.children[char], current + char, results)

    # ---------- ALGORITMA 4: DELETE, O(L) ----------
    def delete(self, word):
        path = []                              # (node_induk, huruf)
        node = self.root
        for char in word:
            if char not in node.children:
                return False
            path.append((node, char))
            node = node.children[char]
        if not node.is_end:
            return False
        node.is_end = False
        node.meaning = ""
        # Pangkas node yang sudah tidak dipakai, dari bawah ke atas
        for parent, char in reversed(path):
            child = parent.children[char]
            if child.is_end or child.children:
                break
            del parent.children[char]
        return True


# ==================================================================
# BAGIAN 2: DATA KAMUS (format  kata=arti, dikelompokkan per topik)
# ==================================================================
KATEGORI = {
"Algoritma": """
algo=singkatan dari algoritma;algoritma=langkah logis menyelesaikan masalah;aljabar=matematika dengan simbol;array=data berindeks berurutan;antrean=deretan menunggu giliran;akar=simpul paling atas pohon;anak=simpul di bawah simpul lain;biner=sistem dua nilai;boolean=tipe benar atau salah;cabang=percabangan alur atau pohon;daun=simpul tanpa anak;deque=antrean dua ujung;edge=sisi penghubung simpul;fungsi=blok kode yang dapat dipanggil;graph=kumpulan simpul dan sisi;greedy=strategi memilih yang terbaik saat ini;hash=nilai hasil pemetaan data;heap=pohon untuk antrean prioritas;indeks=nomor posisi elemen;insert=menambah data;iterasi=pengulangan proses;kompleksitas=ukuran kebutuhan waktu dan memori;linked=saling tertaut;list=daftar berurutan;loop=perulangan;matriks=data dua dimensi;node=simpul pada struktur data;pointer=penunjuk alamat memori;pohon=struktur data hierarkis;queue=struktur FIFO;rekursi=fungsi memanggil dirinya;searching=proses pencarian data;sorting=proses pengurutan data;stack=struktur LIFO;string=rangkaian karakter;struktur=susunan yang teratur;tree=struktur data pohon;trie=pohon pencarian awalan;variabel=wadah penyimpan nilai;vertex=simpul pada graph
""",
"Teknologi": """
aplikasi=program untuk tugas tertentu;akun=identitas pengguna;android=sistem operasi ponsel;bandwidth=kapasitas transfer data;baterai=penyimpan daya;browser=peramban web;bug=kesalahan program;cache=memori simpanan sementara;chip=sirkuit terpadu;cloud=penyimpanan awan;compiler=penerjemah kode ke bahasa mesin;data=fakta yang dapat diolah;database=kumpulan data terstruktur;debug=mencari dan memperbaiki bug;digital=berbasis angka;domain=nama alamat situs;email=surat elektronik;enkripsi=penyandian data;file=berkas digital;firewall=pelindung jaringan;folder=wadah berkas;gadget=perangkat elektronik kecil;hardware=perangkat keras;internet=jaringan global;jaringan=perangkat yang saling terhubung;kamera=alat perekam gambar;kabel=penghantar listrik atau data;keyboard=papan ketik;komputer=mesin pengolah data;kode=instruksi tertulis;laptop=komputer jinjing;layar=bidang tampilan;login=masuk ke akun;memori=penyimpan data;modem=alat penghubung internet;monitor=perangkat tampilan;mouse=alat penunjuk;password=kata sandi;printer=alat pencetak;program=kumpulan instruksi;proses=program yang sedang berjalan;prosesor=otak komputer;python=bahasa pemrograman;robot=mesin otomatis;router=pengatur lalu lintas jaringan;server=penyedia layanan;software=perangkat lunak;sistem=kesatuan komponen;terminal=antarmuka perintah teks;virus=program perusak;website=situs web;wifi=jaringan tanpa kabel
""",
"Hewan": """
anjing=hewan peliharaan setia;angsa=unggas air berleher panjang;ayam=unggas ternak;babi=mamalia bermoncong;badak=hewan bercula;bangau=burung berkaki panjang;banteng=sapi liar;bebek=unggas air;belalang=serangga pelompat;beruang=mamalia besar berbulu;buaya=reptil air buas;burung=hewan bersayap;cacing=hewan lunak tanpa kaki;cicak=reptil kecil di dinding;domba=ternak berbulu wol;elang=burung pemangsa;gajah=mamalia berbelalai;harimau=kucing besar loreng;hiu=ikan pemangsa;ikan=hewan air bersirip;jerapah=hewan berleher sangat panjang;kambing=ternak berjanggut;kancil=rusa kecil cerdik;katak=hewan amfibi;kelinci=hewan bertelinga panjang;kerbau=ternak pembajak sawah;komodo=kadal raksasa Indonesia;kucing=hewan peliharaan mengeong;kuda=hewan tunggangan;kupu=bagian dari kata kupu-kupu;lebah=serangga penghasil madu;lumba=bagian dari kata lumba-lumba;merak=burung berekor indah;monyet=primata berekor;orangutan=kera besar asli Indonesia;panda=beruang pemakan bambu;paus=mamalia laut raksasa;penyu=kura-kura laut;rusa=hewan bertanduk cabang;sapi=ternak penghasil susu;semut=serangga hidup berkoloni;serigala=anjing liar;singa=raja hutan;tikus=hewan pengerat;tupai=hewan pemanjat lincah;ular=reptil tanpa kaki;unta=hewan gurun berpunuk;zebra=kuda belang
""",
"Makanan": """
anggur=buah kecil bertandan;apel=buah renyah;alpukat=buah berdaging lembut;bakso=bola daging berkuah;bakmi=mi olahan;bubur=nasi yang dimasak lembek;cokelat=olahan biji kakao;durian=buah berduri beraroma tajam;gado=bagian dari kata gado-gado;gudeg=masakan nangka khas Yogyakarta;jagung=tanaman pangan berbiji kuning;jambu=buah segar berbiji;jeruk=buah kaya vitamin C;kelapa=buah berair dan bersantan;kentang=umbi sumber karbohidrat;kerupuk=camilan renyah;kopi=minuman berkafein;lontong=beras dalam daun pisang;mangga=buah tropis manis;manggis=buah berkulit ungu;martabak=adonan goreng berisi;melon=buah manis berair;nanas=buah bersisik;nangka=buah besar harum;nasi=beras yang dimasak;pepaya=buah berdaging jingga;pempek=makanan ikan khas Palembang;pisang=buah panjang kuning;rambutan=buah berambut;rawon=sup hitam khas Jawa Timur;rendang=daging berbumbu khas Minang;roti=adonan tepung panggang;salak=buah berkulit sisik;sate=daging tusuk bakar;semangka=buah besar berair;soto=sup berbumbu;susu=cairan bergizi;tahu=olahan kedelai putih;tempe=fermentasi kedelai;teh=minuman daun seduh;tomat=buah sayur merah
""",
"Alam": """
air=cairan sumber kehidupan;angin=udara yang bergerak;awan=kumpulan uap air;badai=angin sangat kencang;batu=benda padat alam;bintang=benda langit bercahaya;bulan=satelit bumi;bumi=planet tempat tinggal;cahaya=sinar yang menerangi;danau=genangan air luas;daratan=permukaan bumi kering;embun=titik air pagi hari;galaksi=gugusan bintang;gempa=guncangan bumi;gunung=daratan menjulang tinggi;hujan=air yang turun dari awan;hutan=lahan penuh pepohonan;komet=benda langit berekor;laut=perairan asin luas;lembah=dataran rendah antara bukit;matahari=bintang pusat tata surya;meteor=batu angkasa yang terbakar;nebula=awan gas dan debu angkasa;ombak=gelombang air laut;orbit=lintasan benda langit;pantai=tepi laut;pasir=butiran batu halus;pelangi=lengkung warna di langit;petir=kilatan listrik di langit;planet=benda pengorbit bintang;pulau=daratan dikelilingi air;salju=kristal es yang turun;satelit=pengorbit planet;sungai=aliran air panjang;tanah=lapisan permukaan bumi;udara=campuran gas yang dihirup
""",
"Kampus": """
absen=daftar kehadiran;akademik=berkaitan dengan pendidikan;alumni=lulusan;beasiswa=bantuan biaya pendidikan;belajar=usaha memperoleh ilmu;buku=lembaran berjilid;catatan=tulisan pengingat;diskusi=bertukar pikiran;dosen=pengajar perguruan tinggi;fakultas=bagian universitas;ijazah=bukti kelulusan;ilmu=pengetahuan tersusun;jadwal=daftar waktu kegiatan;jurnal=terbitan ilmiah;kampus=lingkungan perguruan tinggi;kelas=ruang belajar;kuliah=pelajaran di perguruan tinggi;laporan=uraian hasil kegiatan;mahasiswa=pelajar perguruan tinggi;makalah=karya tulis ilmiah;materi=bahan pelajaran;nilai=ukuran hasil belajar;pensil=alat tulis;penelitian=penyelidikan ilmiah;perpustakaan=tempat koleksi buku;praktikum=latihan di laboratorium;presentasi=pemaparan materi;proyek=rencana pekerjaan;semester=paruh tahun ajaran;seminar=pertemuan ilmiah;skripsi=tugas akhir sarjana;tugas=pekerjaan yang harus diselesaikan;ujian=tes kemampuan;universitas=perguruan tinggi;wisuda=upacara kelulusan
""",
"Profesi": """
akuntan=pengelola catatan keuangan;apoteker=ahli obat;arsitek=perancang bangunan;atlet=olahragawan;bidan=penolong persalinan;dokter=ahli pengobatan;desainer=perancang tampilan;guru=pengajar di sekolah;hakim=pemutus perkara;insinyur=ahli teknik;jaksa=penuntut umum;kasir=petugas pembayaran;koki=juru masak;masinis=pengemudi kereta;montir=ahli perbaikan mesin;nahkoda=pemimpin kapal;nelayan=penangkap ikan;penulis=pembuat karya tulis;pedagang=pelaku jual beli;pelukis=pembuat lukisan;penari=seniman tari;penyanyi=seniman suara;perawat=pemberi asuhan pasien;petani=pengolah lahan;peternak=pemelihara ternak;pilot=penerbang pesawat;polisi=penjaga ketertiban;programmer=pembuat program;sopir=pengemudi mobil;tentara=penjaga pertahanan negara;wartawan=pencari berita
""",
"Benda": """
almari=tempat menyimpan pakaian;bantal=alas kepala saat tidur;bangku=tempat duduk panjang;cangkir=wadah minum bertelinga;cermin=kaca pemantul bayangan;dompet=wadah uang;ember=wadah air;garpu=alat makan bergigi;gelas=wadah minum;gunting=alat pemotong;handuk=kain pengering badan;jendela=lubang angin dan cahaya;jam=penunjuk waktu;karpet=alas lantai;kasur=alas tidur empuk;kunci=alat pembuka gembok;kursi=tempat duduk;lampu=sumber penerangan;lemari=wadah penyimpanan;meja=perabot berpermukaan datar;payung=pelindung dari hujan;piring=wadah makan datar;pintu=jalan masuk ruangan;sabun=bahan pembersih;sapu=alat pembersih lantai;selimut=kain penghangat tidur;sendok=alat makan cekung;sepatu=alas kaki tertutup;sepeda=kendaraan kayuh;tas=wadah bawaan;topi=penutup kepala
""",
"Tempat": """
apotek=tempat membeli obat;bandara=pangkalan pesawat;bank=lembaga simpan pinjam;bioskop=tempat menonton film;desa=wilayah pedesaan;gedung=bangunan besar;halte=tempat menunggu bus;hotel=tempat menginap;kantin=tempat makan di sekolah;kantor=tempat bekerja;kebun=lahan tanaman;kota=wilayah perkotaan;masjid=tempat ibadah umat Islam;gereja=tempat ibadah umat Kristiani;pura=tempat ibadah umat Hindu;vihara=tempat ibadah umat Buddha;museum=tempat koleksi bersejarah;pasar=tempat jual beli;pelabuhan=pangkalan kapal;rumah=bangunan tempat tinggal;sekolah=lembaga pendidikan;stadion=arena olahraga;stasiun=pemberhentian kereta;taman=area hijau untuk bersantai;toko=tempat berjualan
""",
"Sifat": """
adil=tidak berat sebelah;aman=bebas dari bahaya;baik=sesuai harapan;bahagia=perasaan senang dan tenteram;bersih=bebas dari kotoran;berani=tidak takut;besar=berukuran lebih;cantik=elok dipandang;cepat=memerlukan waktu singkat;cerdas=tajam pikiran;dingin=bersuhu rendah;gelap=tanpa cahaya;hangat=agak panas;hemat=tidak boros;indah=sedap dipandang;jujur=tidak berbohong;kecil=berukuran sedikit;kuat=bertenaga besar;lambat=memerlukan waktu lama;luas=berbidang lebar;mahal=berharga tinggi;murah=berharga rendah;panas=bersuhu tinggi;panjang=berjarak jauh ujungnya;pendek=berjarak dekat ujungnya;rajin=giat bekerja;ramah=manis tutur dan sikapnya;sabar=tahan menghadapi cobaan;sehat=bebas dari sakit;sopan=hormat dan tertib;tenang=tidak gelisah;tinggi=berjarak jauh dari bawah
""",
"Kegiatan": """
ajar=memberi petunjuk ilmu;ambil=memegang lalu membawa;baca=melihat dan memahami tulisan;bangun=terjaga atau mendirikan;bantu=memberi pertolongan;beli=memperoleh dengan uang;bicara=mengucapkan kata;cari=berusaha menemukan;cuci=membersihkan dengan air;datang=tiba di tempat;dengar=menangkap suara;duduk=bertumpu pada pantat;gambar=membuat tiruan bentuk;hitung=menjumlah dan mengurai angka;jalan=melangkah berpindah;jual=menukar barang dengan uang;lari=bergerak cepat dengan kaki;lihat=menggunakan mata;main=melakukan hal untuk bersenang;makan=memasukkan makanan ke mulut;masak=mengolah bahan makanan;mandi=membersihkan badan;minum=memasukkan cairan ke mulut;nyanyi=melagukan suara;pergi=meninggalkan tempat;pikir=menggunakan akal;renang=bergerak di air;simpan=menaruh agar aman;tanya=meminta keterangan;tidur=beristirahat dengan mata terpejam;tulis=membuat huruf atau angka
""",
}


def muat_data():
    """Mengubah teks di atas menjadi pasangan (kata, arti, kategori)."""
    for kategori, teks in KATEGORI.items():
        for pasangan in teks.strip().split(";"):
            kata, arti = pasangan.split("=", 1)
            yield kata.strip(), arti.strip(), kategori


# ==================================================================
# BAGIAN 3: MENYIAPKAN TRIE DAN WARNA
# ==================================================================
BG, PANEL, INPUT = "#0b0620", "#1a1140", "#2b1d63"
TEKS, REDUP = "#f5f3ff", "#a99fd6"
CYAN, PINK, KUNING, HIJAU = "#22d3ee", "#f472b6", "#fde047", "#4ade80"
ORBIT = [CYAN, PINK, KUNING, HIJAU, "#818cf8", "#fb923c"]
BATAS_PLANET = 45
WARNA_KATEGORI = {"Algoritma": "#22d3ee", "Teknologi": "#818cf8", "Hewan": "#fb923c",
                  "Makanan": "#f472b6", "Alam": "#4ade80", "Kampus": "#fde047", "Buatanku": "#f5f3ff", "Profesi": "#c4b5fd",
                  "Benda": "#fcd34d", "Tempat": "#67e8f9", "Sifat": "#f9a8d4", "Kegiatan": "#86efac"}

# session_state menjaga Trie agar kata baru tidak hilang saat halaman diperbarui
if "trie" not in st.session_state:
    trie_baru, kategori_baru = Trie(), {}
    for kata, arti, kategori in muat_data():
        trie_baru.insert(kata, arti)                 # <-- memakai Trie
        kategori_baru[kata] = kategori
    st.session_state.trie = trie_baru
    st.session_state.kategori = kategori_baru
    st.session_state.cari = ""
    st.session_state.pesan = ""

trie = st.session_state.trie
kategori_kata = st.session_state.kategori


# ==================================================================
# BAGIAN 4: AKSI PENGGUNA
# ==================================================================
def set_cari(teks):
    st.session_state.cari = teks


def kata_acak():
    semua = trie.starts_with("")                     # <-- memakai Trie
    if semua:
        kata = random.choice(semua)
        set_cari(kata)
        st.session_state.pesan = f"Mendarat di planet '{kata}'!"


def tambah():
    kata = st.session_state.kata_baru.strip().lower()
    arti = st.session_state.arti_baru.strip()
    if not kata or not arti:
        st.session_state.pesan = "Kata dan arti harus diisi."
        return
    trie.insert(kata, arti)                          # <-- memakai Trie
    kategori_kata.setdefault(kata, "Buatanku")
    set_cari(kata)
    st.session_state.kata_baru = ""
    st.session_state.arti_baru = ""
    st.session_state.pesan = f"Kata '{kata}' disimpan."


def hapus():
    kata = st.session_state.kata_baru.strip().lower()
    if trie.delete(kata):                            # <-- memakai Trie
        kategori_kata.pop(kata, None)
        st.session_state.kata_baru = ""
        st.session_state.pesan = f"Kata '{kata}' dihapus."
    else:
        st.session_state.pesan = "Kata tidak ditemukan."


# ==================================================================
# BAGIAN 5: MENGGAMBAR PETA GALAKSI (SVG)
# ==================================================================
def bintang(lebar, tinggi):
    acak = random.Random(3)
    return "".join(f'<circle cx="{acak.randint(0, int(lebar))}" cy="{acak.randint(0, int(tinggi))}" '
                   f'r="1" fill="{REDUP}"/>' for _ in range(130))


def tulisan(x, y, isi, warna, ukuran=14, tebal="bold"):
    return (f'<text x="{x}" y="{y}" fill="{warna}" font-family="Arial" font-size="{ukuran}" '
            f'font-weight="{tebal}" text-anchor="middle" dominant-baseline="central">'
            f'{html.escape(isi)}</text>')


def planet(x, y, huruf, warna, node):
    cincin = (f'<ellipse cx="{x}" cy="{y}" rx="21" ry="18" fill="none" stroke="{CYAN}" '
              f'stroke-width="2"/>') if node.is_end else ""
    return (cincin + f'<circle cx="{x}" cy="{y}" r="16" fill="{warna}" stroke="{REDUP}"/>'
            + tulisan(x, y, huruf, TEKS if warna == INPUT else BG))


def garis(x1, y1, x2, y2, warna, tebal=1):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{warna}" stroke-width="{tebal}"/>'


def peta_orbit():
    """Tampilan awal: ROOT di tengah, huruf pertama mengelilinginya."""
    lebar, tinggi = 760, 540
    cx, cy, rx, ry = 380, 270, 320, 215
    isi = bintang(lebar, tinggi)
    isi += (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" '
            f'stroke="{INPUT}" stroke-dasharray="4 4"/>')
    anak = sorted(trie.root.children)
    for i, huruf in enumerate(anak):
        sudut = 2 * math.pi * i / len(anak) - math.pi / 2
        x, y = cx + rx * math.cos(sudut), cy + ry * math.sin(sudut)
        isi += garis(cx, cy, x, y, INPUT)
        isi += planet(x, y, huruf, ORBIT[i % 6], trie.root.children[huruf])
        isi += tulisan(x, y + 29, f"{len(trie.starts_with(huruf))} kata", REDUP, 10, "normal")
    isi += f'<circle cx="{cx}" cy="{cy}" r="46" fill="{KUNING}" stroke="{PINK}" stroke-width="4"/>'
    isi += tulisan(cx, cy, "ROOT", BG, 17)
    return isi, lebar, tinggi


def pilih_node(prefix):
    """Memilih node yang digambar: jalur awalan, saudaranya, dan turunannya."""
    tampil = {"": trie.root}
    node, teks = trie.root, ""
    for huruf in prefix:
        for c, anak in node.children.items():
            tampil[teks + c] = anak
        if huruf not in node.children:
            return tampil
        node, teks = node.children[huruf], teks + huruf
    antre, jumlah = [(node, teks)], 0                # BFS dari ujung awalan
    while antre and jumlah < BATAS_PLANET:
        node, teks = antre.pop(0)
        for c in sorted(node.children):
            tampil[teks + c] = node.children[c]
            antre.append((node.children[c], teks + c))
            jumlah += 1
    return tampil


def hitung_posisi(teks, tampil, posisi, daun):
    anak = [teks + c for c in sorted(tampil[teks].children) if teks + c in tampil]
    if anak:
        xs = [hitung_posisi(a, tampil, posisi, daun) for a in anak]
        x = (xs[0] + xs[-1]) / 2
    else:
        x = 36 + daun[0] * 46
        daun[0] += 1
    posisi[teks] = (x, 34 + len(teks) * 56)
    return x


def peta_cabang(prefix):
    tampil = pilih_node(prefix)
    posisi = {}
    hitung_posisi("", tampil, posisi, [0])
    xs = [x for x, _ in posisi.values()]
    lebar = max(760, max(xs) + 50)
    tinggi = max(540, max(y for _, y in posisi.values()) + 60)
    geser = max(0, (lebar - (max(xs) + min(xs))) / 2)
    posisi = {t: (x + geser, y) for t, (x, y) in posisi.items()}

    def warna(teks):
        if prefix.startswith(teks):
            return KUNING
        if teks.startswith(prefix):
            return HIJAU
        return INPUT

    isi = bintang(lebar, tinggi)
    for teks, (x, y) in posisi.items():
        if teks:
            px, py = posisi[teks[:-1]]
            w = warna(teks)
            isi += garis(px, py, x, y, w, 1 if w == INPUT else 3)
    for teks, (x, y) in posisi.items():
        node = tampil[teks]
        isi += planet(x, y, teks[-1] if teks else "✦", warna(teks), node)
        if node.children and not any(teks + c in tampil for c in node.children):
            isi += tulisan(x, y + 29, f"+{len(trie.starts_with(teks))}", REDUP, 10, "normal")
    if prefix in posisi:                              # cincin berdenyut
        x, y = posisi[prefix]
        isi += (f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{PINK}" stroke-width="3">'
                f'<animate attributeName="r" values="20;31;20" dur="1.2s" repeatCount="indefinite"/>'
                f'</circle>')
    return isi, lebar, tinggi


def tampilkan_peta(prefix):
    isi, lebar, tinggi = peta_cabang(prefix) if prefix else peta_orbit()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lebar}" height="{tinggi}" '
           f'viewBox="0 0 {lebar} {tinggi}">{isi}</svg>')
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    # pohon yang sangat lebar bisa digeser ke samping
    gaya = "width:100%" if lebar <= 1000 else f"width:{int(lebar)}px;max-width:none"
    st.markdown(f'<div style="overflow:auto;background:{BG};border-radius:12px">'
                f'<img src="data:image/svg+xml;base64,{data}" style="{gaya}"></div>',
                unsafe_allow_html=True)


# ==================================================================
# BAGIAN 6: TAMPILAN WEB (STREAMLIT)
# ==================================================================
st.markdown(f"""<style>
.stApp {{ background-color:{BG};
  background-image:radial-gradient({REDUP} 1px, transparent 1px),
                   radial-gradient({CYAN} 1px, transparent 1px);
  background-size:97px 97px, 151px 151px; background-position:0 0, 40px 60px; }}
header[data-testid="stHeader"] {{ background:transparent; }}
.stApp h1, .stApp h3, .stApp p, .stApp label {{ color:{TEKS}; }}
.stTextInput input {{ background:{INPUT}; color:{TEKS}; }}
.stButton button {{ background:{PANEL}; border:2px solid {PINK}; width:100%; }}
.stButton button:hover {{ border-color:{CYAN}; }}
.stButton button p {{ font-weight:700; }}
</style>
<h1 style="margin:0;padding:0"><span style="color:{CYAN}">✦ GALAKSI KATA</span></h1>
<p style="color:{PINK} !important">Jelajahi kata dengan algoritma Trie (Prefix Tree Search)</p>
""", unsafe_allow_html=True)

kiri, kanan = st.columns([1, 2])

with kiri:
    st.text_input("🔭 CARI KATA (tekan Enter)", key="cari")
    prefix = st.session_state.cari.strip().lower()
    hasil = trie.starts_with(prefix)                 # <-- memakai Trie
    arti = trie.search(prefix)                       # <-- memakai Trie

    st.markdown(f'<p style="color:{HIJAU} !important">{len(hasil)} kata ditemukan</p>',
                unsafe_allow_html=True)
    daftar = "".join(f'<div style="color:{WARNA_KATEGORI[kategori_kata[k]]}">{html.escape(k)}</div>'
                     for k in hasil)
    st.markdown(f'<div style="background:{INPUT};height:230px;overflow:auto;border-radius:8px;'
                f'padding:8px 14px">{daftar}</div>', unsafe_allow_html=True)
    if arti is not None:
        st.markdown(f'<p><b>{html.escape(prefix)}</b> [{kategori_kata[prefix]}]<br>'
                    f'{html.escape(arti)}</p>', unsafe_allow_html=True)

    st.text_input("KATA", key="kata_baru")
    st.text_input("ARTI", key="arti_baru")
    a, b, c = st.columns(3)
    a.button("＋ Tambah", on_click=tambah)
    b.button("✕ Hapus", on_click=hapus)
    c.button("🎲 Acak", on_click=kata_acak)
    if st.session_state.pesan:
        st.info(st.session_state.pesan)

with kanan:
    st.markdown("### 🪐 Peta Pohon Trie")
    st.caption("Kuning = jalur awalan | Hijau = hasil saran | Cincin = akhir kata")

    tampilkan_peta(prefix)

    # Tombol planet: pengganti klik planet di aplikasi desktop
    node = trie._find_node(prefix)
    huruf_lanjut = sorted(node.children) if node is not None else []
    if huruf_lanjut:
        st.caption("Jelajahi planet berikutnya:")
        for awal in range(0, len(huruf_lanjut), 13):
            kolom = st.columns(13)
            for k, huruf in zip(kolom, huruf_lanjut[awal:awal + 13]):
                k.button(huruf, key=f"planet_{huruf}", on_click=set_cari, args=(prefix + huruf,))
    if prefix:
        st.button("⟲ Kembali ke orbit", on_click=set_cari, args=("",))
