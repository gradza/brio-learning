// 457 React Native: komentar produk (artefak; RN tidak dijalankan di VM).
import React, { useRef, useState } from "react";
import {
  FlatList,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";

type Komentar = { id: string; penulis: string; teks: string };

// 15 komentar awal; id stabil dipakai keyExtractor (bukan indeks array).
export const KOMENTAR_AWAL: Komentar[] = Array.from({ length: 15 }, (_, i) => ({
  id: `komentar-${i + 1}`,
  penulis: `Pembeli ${i + 1}`,
  teks: `Komentar pembeli ${i + 1} tentang produk ini.`,
}));

function renderKomentar({ item }: { item: Komentar }) {
  return (
    <View style={styles.kartu}>
      <Text style={styles.penulis}>{item.penulis}</Text>
      {/* Teks panjang membungkus di dalam gelembung, tidak terpotong. */}
      <Text style={styles.teksKomentar}>{item.teks}</Text>
    </View>
  );
}

export default function KomentarProduk() {
  const [komentar, setKomentar] = useState<Komentar[]>(KOMENTAR_AWAL);
  const [teks, setTeks] = useState("");
  const daftarRef = useRef<FlatList<Komentar>>(null);
  const perluScrollRef = useRef(false);
  // Tombol nonaktif bila input kosong atau hanya spasi.
  const bisaKirim = teks.trim().length > 0;

  const kirim = () => {
    if (!bisaKirim) return;
    const baru: Komentar = {
      id: `komentar-${Date.now()}`,
      penulis: "Saya",
      teks: teks.trim(),
    };
    perluScrollRef.current = true;
    setKomentar((prev) => [...prev, baru]); // tambah ke state
    setTeks(""); // kosongkan input
  };

  return (
    <SafeAreaView style={styles.layar}>
      <KeyboardAvoidingView
        style={styles.layar}
        behavior={Platform.OS === "ios" ? "padding" : "height"}
      >
        <Text style={styles.judul}>Komentar Produk</Text>
        <FlatList
          ref={daftarRef}
          data={komentar}
          keyExtractor={(item) => item.id}
          renderItem={renderKomentar}
          initialNumToRender={10}
          maxToRenderPerBatch={10}
          windowSize={5}
          onContentSizeChange={() => {
            // Scroll ke komentar terbaru sesudah item baru benar-benar terpasang.
            if (perluScrollRef.current) {
              perluScrollRef.current = false;
              daftarRef.current?.scrollToEnd({ animated: true });
            }
          }}
          ListEmptyComponent={
            <View style={styles.kosong}>
              <Text>Belum ada komentar. Jadilah yang pertama berkomentar.</Text>
            </View>
          }
        />
        <View style={styles.barisInput}>
          <TextInput
            style={styles.input}
            value={teks}
            onChangeText={setTeks}
            placeholder="Tulis komentar..."
            multiline
            accessibilityLabel="Tulis komentar"
          />
          <Pressable
            onPress={kirim}
            disabled={!bisaKirim}
            style={({ pressed }) => [
              styles.tombolKirim,
              pressed && styles.tombolDitekan,
              !bisaKirim && styles.tombolNonaktif,
            ]}
            accessibilityRole="button"
            accessibilityState={{ disabled: !bisaKirim }}
          >
            <Text style={styles.teksTombol}>Kirim</Text>
          </Pressable>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

// Bayangan per platform: shadow* di iOS, elevation di Android.
const bayangan = Platform.select({
  ios: {
    shadowColor: "#000000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.15,
    shadowRadius: 4,
  },
  android: { elevation: 3 },
  default: {},
});

const styles = StyleSheet.create({
  layar: { flex: 1, backgroundColor: "#ffffff" },
  judul: { fontSize: 20, fontWeight: "700", padding: 16 },
  kartu: {
    alignSelf: "flex-start",
    maxWidth: "85%",
    marginHorizontal: 16,
    marginVertical: 6,
    padding: 12,
    borderRadius: 10,
    backgroundColor: "#f3f4f6",
    ...bayangan,
  },
  penulis: { fontSize: 13, fontWeight: "700", marginBottom: 4 },
  teksKomentar: { fontSize: 15, flexShrink: 1 },
  kosong: { padding: 24, alignItems: "center" },
  barisInput: {
    flexDirection: "row",
    alignItems: "flex-end",
    gap: 8,
    padding: 12,
    borderTopWidth: 1,
    borderTopColor: "#e5e7eb",
  },
  input: {
    flex: 1,
    minHeight: 48, // tinggi sentuh >= 44
    maxHeight: 120,
    borderWidth: 1,
    borderColor: "#d1d5db",
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 15,
  },
  tombolKirim: {
    minHeight: 48, // tinggi sentuh >= 44
    minWidth: 72,
    justifyContent: "center",
    alignItems: "center",
    borderRadius: 10,
    paddingHorizontal: 16,
    backgroundColor: "#2563eb",
  },
  tombolDitekan: { opacity: 0.7 },
  tombolNonaktif: { opacity: 0.4, backgroundColor: "#9ca3af" },
  teksTombol: { color: "#ffffff", fontSize: 15, fontWeight: "700" },
});
