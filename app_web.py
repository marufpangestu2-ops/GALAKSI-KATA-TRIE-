"""
Aplikasi Kamus Pintar (Autocomplete) dengan Algoritma Trie (Prefix Tree) - Versi Web
"""
import math
import random
import streamlit as st

st.set_page_config(
    page_title="Galaksi Kata - Kamus Trie",
    page_icon="🪐",
    layout="wide",
)

# ==================================================================
# BAGIAN 1: ALGORITMA TRIE (PREFIX TREE SEARCH)
# ==================================================================
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.meaning = ""


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, meaning):
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.meaning = meaning

    def _find_node(self, text):
        node = self.root
        for char in text:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def search(self, word):
        node = self._find_node(word)
        if node is not None and node.is_end:
            return node.meaning
        return None

    def starts_with(self, prefix):
        node = self._find_node(prefix)
        results = []
        if node is not None:
            self._dfs(node, prefix, results)
        return results

    def _dfs(self, node, current, results):
        if node.is_end:
            results.append(current)
        for char in sorted(node.children):
            self._dfs(node.children[char], current + char, results)

    def delete(self, word):
        path = []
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
        for parent, char in reversed(path):
            child = parent.children[char]
            if child.is_end or child.children:
                break
            del parent.children[char]
        return True


# ==================================================================
# BAGIAN 2: DATA KAMUS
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
