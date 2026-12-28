"""
Aplikasi Kamus Pintar (Autocomplete) dengan Algoritma Trie (Prefix Tree)
Jalankan:  python kamus_trie.py
"""
import math
import random
import tkinter as tk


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
# BAGIAN 3: TEMA "GALAKSI KATA" DAN KOMPONEN GUI
# ==================================================================
BG     = "#0b0620"   # langit malam
PANEL  = "#1a1140"
INPUT  = "#2b1d63"
TEKS   = "#f5f3ff"
REDUP  = "#a99fd6"
CYAN   = "#22d3ee"
PINK   = "#f472b6"
KUNING = "#fde047"   # jalur awalan
HIJAU  = "#4ade80"   # cabang hasil saran
MERAH  = "#fb7185"
FONT   = "Segoe UI"
WARNA_KATEGORI = {"Algoritma": CYAN, "Teknologi": "#818cf8", "Hewan": "#fb923c",
                  "Makanan": PINK, "Alam": HIJAU, "Kampus": KUNING, "Buatanku": TEKS, "Profesi": "#c4b5fd",
                  "Benda": "#fcd34d", "Tempat": "#67e8f9", "Sifat": "#f9a8d4", "Kegiatan": "#86efac"}


def buat_tombol(induk, teks, warna, perintah):
    tombol = tk.Label(induk, text=teks, bg=warna, fg=BG, cursor="hand2",
                      font=(FONT, 10, "bold"), padx=10, pady=7)
    tombol.bind("<Button-1>", lambda _e: perintah())
    tombol.bind("<Enter>", lambda _e: tombol.config(bg=TEKS))
    tombol.bind("<Leave>", lambda _e: tombol.config(bg=warna))
    return tombol


def buat_entry(induk, ukuran=11, **opsi):
    return tk.Entry(induk, bg=INPUT, fg=TEKS, insertbackground=TEKS, relief="flat",
                    font=(FONT, ukuran), highlightthickness=2,
                    highlightbackground=INPUT, highlightcolor=PINK, **opsi)


def buat_label(induk, teks="", warna=TEKS, ukuran=10, tebal="normal", **opsi):
    return tk.Label(induk, text=teks, bg=induk["bg"], fg=warna,
                    font=(FONT, ukuran, tebal), **opsi)


# ==================================================================
# BAGIAN 4: APLIKASI UTAMA
# ==================================================================
class AplikasiKamus:
    BATAS_PLANET = 45      # jumlah node turunan yang digambar agar tidak sesak

    def __init__(self, root):
        self.trie = Trie()
        self.kategori = {}
        for kata, arti, kategori in muat_data():
            self.trie.insert(kata, arti)               # <-- memakai Trie
            self.kategori[kata] = kategori

        root.title("Galaksi Kata - Kamus Trie (Prefix Tree Search)")
        root.geometry("1100x700")
        root.minsize(960, 660)
        root.configure(bg=BG)

        self.header = tk.Canvas(root, bg=BG, height=84, highlightthickness=0)
        self.header.pack(fill="x")
        self.buat_header()

        isi = tk.Frame(root, bg=BG)
        isi.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        self.buat_panel_kiri(isi)
        self.buat_panel_galaksi(isi)

        self.denyut = 0
        self.entry_cari.focus()
        self.perbarui_saran()
        self.animasi()

    # ---------- Judul dengan bintang berkelip ----------
    def buat_header(self):
        acak = random.Random(7)
        self.bintang = []
        for _ in range(110):
            x, y = acak.randint(0, 1900), acak.randint(2, 80)
            self.bintang.append(self.header.create_oval(x, y, x + 2, y + 2,
                                                        fill=REDUP, outline=""))
        self.header.create_text(24, 30, anchor="w", text="✦ GALAKSI KATA",
                                fill=CYAN, font=(FONT, 24, "bold"))
        self.header.create_text(26, 64, anchor="w", fill=PINK, font=(FONT, 10),
                                text="Jelajahi kata dengan algoritma Trie (Prefix Tree Search)")

    def buat_panel_kiri(self, induk):
        kiri = tk.Frame(induk, bg=PANEL, width=330, padx=16, pady=12)
        kiri.pack(side="left", fill="y")
        kiri.pack_propagate(False)

        buat_label(kiri, "🔭 CARI KATA", REDUP, 9, "bold").pack(anchor="w")
        self.var_cari = tk.StringVar()
        self.entry_cari = buat_entry(kiri, 15, textvariable=self.var_cari)
        self.entry_cari.pack(fill="x", ipady=5, pady=(4, 4))
        self.var_cari.trace_add("write", lambda *_: self.perbarui_saran())

        self.label_info = buat_label(kiri, "", HIJAU, 9)
        self.label_info.pack(anchor="w")

        kotak = tk.Frame(kiri, bg=PANEL)
        kotak.pack(fill="both", expand=True, pady=(2, 6))
        self.listbox = tk.Listbox(kotak, bg=INPUT, fg=TEKS, font=(FONT, 11), height=5,
                                  relief="flat", highlightthickness=0, activestyle="none",
                                  selectbackground=PINK, selectforeground=BG,
                                  exportselection=False)
        geser = tk.Scrollbar(kotak, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=geser.set)
        geser.pack(side="right", fill="y")
        self.listbox.pack(side="left", fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.tampilkan_arti)

        self.label_arti = buat_label(kiri, "", TEKS, 11, wraplength=290,
                                     justify="left", anchor="nw", height=3)
        self.label_arti.pack(fill="x")

        buat_label(kiri, "KATA", REDUP, 9, "bold").pack(anchor="w")
        self.entry_kata = buat_entry(kiri)
        self.entry_kata.pack(fill="x", ipady=2, pady=2)
        buat_label(kiri, "ARTI", REDUP, 9, "bold").pack(anchor="w")
        self.entry_arti = buat_entry(kiri)
        self.entry_arti.pack(fill="x", ipady=2, pady=2)

        baris = tk.Frame(kiri, bg=PANEL)
        baris.pack(fill="x", pady=(8, 2))
        buat_tombol(baris, "＋ Tambah", HIJAU, self.tambah).pack(side="left")
        buat_tombol(baris, "✕ Hapus", MERAH, self.hapus).pack(side="left", padx=8)
        buat_tombol(baris, "🎲 Acak", KUNING, self.kata_acak).pack(side="right")

        self.label_status = buat_label(kiri, "", REDUP, 9, wraplength=290)
        self.label_status.pack(anchor="w")

    def buat_panel_galaksi(self, induk):
        kanan = tk.Frame(induk, bg=PANEL, padx=10, pady=10)
        kanan.pack(side="left", fill="both", expand=True, padx=(14, 0))
        buat_label(kanan, "🪐 PETA POHON TRIE", REDUP, 9, "bold").pack(anchor="w")
        buat_label(kanan, "Kuning = jalur awalan  |  Hijau = hasil saran  |  Cincin = akhir kata"
                          "  |  Klik planet untuk menjelajah", REDUP, 9).pack(anchor="w")
        area = tk.Frame(kanan, bg=PANEL)
        area.pack(fill="both", expand=True, pady=(8, 0))
        self.canvas = tk.Canvas(area, bg=BG, highlightthickness=0)
        geser_y = tk.Scrollbar(area, orient="vertical", command=self.canvas.yview)
        geser_x = tk.Scrollbar(area, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=geser_y.set, xscrollcommand=geser_x.set)
        geser_y.pack(side="right", fill="y")
        geser_x.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda _e: self.gambar_pohon(self.prefix()))

    # ---------- Menggambar ----------
    def prefix(self):
        return self.var_cari.get().strip().lower()

    def gambar_planet(self, teks, x, y, warna, node, r=16):
        label = "planet_" + str(len(self.canvas.find_all()))
        if node.is_end:
            self.canvas.create_oval(x - r - 5, y - r - 2, x + r + 5, y + r + 2,
                                    outline=CYAN, width=2, tags=label)
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=warna,
                                outline=REDUP, tags=label)
        self.canvas.create_text(x, y, text=teks[-1] if teks else "✦",
                                fill=TEKS if warna == INPUT else BG,
                                font=(FONT, 12, "bold"), tags=label)
        self.canvas.tag_bind(label, "<Button-1>", lambda _e: self.var_cari.set(teks))

    def gambar_bintang(self, lebar, tinggi):
        acak = random.Random(3)
        for _ in range(130):
            x, y = acak.randint(0, int(lebar)), acak.randint(0, int(tinggi))
            self.canvas.create_oval(x, y, x + 1, y + 1, outline=REDUP)

    def gambar_pohon(self, prefix):
        self.canvas.delete("all")
        lebar = max(self.canvas.winfo_width(), 700)
        tinggi = max(self.canvas.winfo_height(), 480)
        if prefix:
            self.gambar_cabang(prefix, lebar, tinggi)
        else:
            self.gambar_tata_surya(lebar, tinggi)

    def gambar_tata_surya(self, lebar, tinggi):
        """Tampilan awal: akar di tengah, huruf pertama mengorbit."""
        self.gambar_bintang(lebar, tinggi)
        cx, cy = lebar / 2, tinggi / 2
        rx, ry = lebar / 2 - 60, tinggi / 2 - 55
        anak = sorted(self.trie.root.children)
        self.canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry,
                                outline=INPUT, dash=(4, 4))
        daftar_warna = [CYAN, PINK, KUNING, HIJAU, "#818cf8", "#fb923c"]
        for i, huruf in enumerate(anak):
            sudut = 2 * math.pi * i / len(anak) - math.pi / 2
            x, y = cx + rx * math.cos(sudut), cy + ry * math.sin(sudut)
            self.canvas.create_line(cx, cy, x, y, fill=INPUT)
            self.gambar_planet(huruf, x, y, daftar_warna[i % 6],
                               self.trie.root.children[huruf])
            self.canvas.create_text(x, y + 29, fill=REDUP, font=(FONT, 8),
                                    text=f"{len(self.trie.starts_with(huruf))} kata")
        self.canvas.create_oval(cx - 46, cy - 46, cx + 46, cy + 46, fill=KUNING,
                                outline=PINK, width=4)
        self.canvas.create_text(cx, cy, text="ROOT", fill=BG, font=(FONT, 14, "bold"))
        self.canvas.configure(scrollregion=(0, 0, lebar, tinggi))
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

    def pilih_node(self, prefix):
        """Memilih node yang digambar: jalur awalan, saudaranya, dan turunannya."""
        tampil = {"": self.trie.root}
        node, teks = self.trie.root, ""
        for huruf in prefix:
            for c, anak in node.children.items():
                tampil[teks + c] = anak
            if huruf not in node.children:
                return tampil
            node, teks = node.children[huruf], teks + huruf
        antre, jumlah = [(node, teks)], 0             # BFS dari ujung awalan
        while antre and jumlah < self.BATAS_PLANET:
            node, teks = antre.pop(0)
            for c in sorted(node.children):
                tampil[teks + c] = node.children[c]
                antre.append((node.children[c], teks + c))
                jumlah += 1
        return tampil

    def hitung_posisi(self, teks, tampil, posisi, daun):
        anak = [teks + c for c in sorted(tampil[teks].children) if teks + c in tampil]
        if anak:
            xs = [self.hitung_posisi(a, tampil, posisi, daun) for a in anak]
            x = (xs[0] + xs[-1]) / 2
        else:
            x = 36 + daun[0] * 46
            daun[0] += 1
        posisi[teks] = (x, 34 + len(teks) * 56)
        return x

    def gambar_cabang(self, prefix, lebar, tinggi):
        tampil = self.pilih_node(prefix)
        posisi = {}
        self.hitung_posisi("", tampil, posisi, [0])
        xs = [x for x, _ in posisi.values()]
        geser = max(0, (lebar - (max(xs) + min(xs))) / 2)     # ke tengah
        posisi = {t: (x + geser, y) for t, (x, y) in posisi.items()}
        lebar = max(lebar, max(xs) + 50)
        tinggi = max(tinggi, max(y for _, y in posisi.values()) + 60)
        self.gambar_bintang(lebar, tinggi)

        def warna(teks):
            if prefix.startswith(teks):
                return KUNING
            if teks.startswith(prefix):
                return HIJAU
            return INPUT

        for teks, (x, y) in posisi.items():
            if teks:
                px, py = posisi[teks[:-1]]
                w = warna(teks)
                self.canvas.create_line(px, py, x, y, fill=w, width=1 if w == INPUT else 3)
        for teks, (x, y) in posisi.items():
            node = tampil[teks]
            self.gambar_planet(teks, x, y, warna(teks), node)
            tersembunyi = node.children and not any(teks + c in tampil for c in node.children)
            if tersembunyi:
                self.canvas.create_text(x, y + 29, fill=REDUP, font=(FONT, 8),
                                        text=f"+{len(self.trie.starts_with(teks))}")
        self.canvas.configure(scrollregion=(0, 0, lebar, tinggi))
        if prefix in posisi:
            x, y = posisi[prefix]
            self.canvas.create_oval(x, y, x, y, outline=PINK, width=3, tags="denyut")
            self.titik = (x, y)
            self.canvas.xview_moveto(max(0, x - self.canvas.winfo_width() / 2) / lebar)
            self.canvas.yview_moveto(max(0, y - self.canvas.winfo_height() / 2) / tinggi)

    def animasi(self):
        """Cincin berdenyut di posisi awalan dan bintang berkelip."""
        self.denyut = (self.denyut + 1) % 12
        if self.canvas.find_withtag("denyut"):
            x, y = self.titik
            r = 20 + self.denyut
            self.canvas.coords("denyut", x - r, y - r, x + r, y + r)
        for bintang in random.sample(self.bintang, 8):
            self.header.itemconfig(bintang, fill=random.choice([TEKS, REDUP, CYAN, BG]))
        self.canvas.after(90, self.animasi)

    # ---------- Aksi pengguna ----------
    def perbarui_saran(self):
        prefix = self.prefix()
        hasil = self.trie.starts_with(prefix)          # <-- memakai Trie
        self.listbox.delete(0, tk.END)
        for i, kata in enumerate(hasil):
            self.listbox.insert(tk.END, "  " + kata)
            self.listbox.itemconfig(i, fg=WARNA_KATEGORI[self.kategori[kata]])
        self.label_info.config(text=f"{len(hasil)} kata ditemukan",
                               fg=HIJAU if hasil else MERAH)
        self.tulis_arti(prefix)
        self.gambar_pohon(prefix)

    def tulis_arti(self, kata):
        arti = self.trie.search(kata)                  # <-- memakai Trie
        if arti is None:
            self.label_arti.config(text="")
        else:
            self.label_arti.config(text=f"{kata}  [{self.kategori[kata]}]\n{arti}")

    def tampilkan_arti(self, _event):
        pilihan = self.listbox.curselection()
        if pilihan:
            kata = self.listbox.get(pilihan[0]).strip()
            self.tulis_arti(kata)
            self.entry_kata.delete(0, tk.END)
            self.entry_kata.insert(0, kata)

    def kata_acak(self):
        kata = random.choice(self.trie.starts_with(""))   # <-- memakai Trie
        self.var_cari.set(kata)
        self.status(f"Mendarat di planet '{kata}'!", CYAN)

    def status(self, pesan, warna):
        self.label_status.config(text=pesan, fg=warna)

    def tambah(self):
        kata = self.entry_kata.get().strip().lower()
        arti = self.entry_arti.get().strip()
        if not kata or not arti:
            self.status("Kata dan arti harus diisi.", MERAH)
            return
        self.trie.insert(kata, arti)                   # <-- memakai Trie
        self.kategori.setdefault(kata, "Buatanku")
        self.entry_kata.delete(0, tk.END)
        self.entry_arti.delete(0, tk.END)
        self.var_cari.set(kata)
        self.perbarui_saran()
        self.status(f"Kata '{kata}' disimpan.", HIJAU)

    def hapus(self):
        kata = self.entry_kata.get().strip().lower()
        if self.trie.delete(kata):                     # <-- memakai Trie
            self.kategori.pop(kata, None)
            self.entry_kata.delete(0, tk.END)
            self.perbarui_saran()
            self.status(f"Kata '{kata}' dihapus.", HIJAU)
        else:
            self.status("Kata tidak ditemukan.", MERAH)


if __name__ == "__main__":
    window = tk.Tk()
    AplikasiKamus(window)
    window.mainloop()