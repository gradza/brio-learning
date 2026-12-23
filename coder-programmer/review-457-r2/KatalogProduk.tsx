// 457 React Native: katalog produk FlatList (artefak; RN tidak dijalankan di VM).
import React from "react";
import {
  FlatList,
  Platform,
  Pressable,
  SafeAreaView,
  StyleSheet,
  Text,
  View,
} from "react-native";

type Produk = { id: string; nama: string; harga: number };

// Katalog 30 produk; id stabil dipakai keyExtractor (bukan indeks array).
export const PRODUK: Produk[] = Array.from({ length: 30 }, (_, i) => ({
  id: `produk-${i + 1}`,
  nama: `Produk ${i + 1}`,
  harga: (i + 1) * 10000,
}));

function KartuProduk({ item, onPilih }: { item: Produk; onPilih: (p: Produk) => void }) {
  return (
    <Pressable
      onPress={() => onPilih(item)}
      android_ripple={{ color: "#dbeafe" }}
      style={({ pressed }) => [
        styles.kartu,
        // Umpan balik sentuh per platform: ripple Android, opacity iOS.
        Platform.select({
          ios: { opacity: pressed ? 0.6 : 1 },
          android: { opacity: 1 },
          default: { opacity: pressed ? 0.8 : 1 },
        }),
      ]}
      accessibilityRole="button"
      accessibilityLabel={item.nama}
    >
      <Text style={styles.nama}>{item.nama}</Text>
      <Text style={styles.harga}>Rp{item.harga.toLocaleString("id-ID")}</Text>
    </Pressable>
  );
}

// renderItem dipisah dari komponen layar agar tidak dibuat ulang tiap render induk.
function buatRenderItem(onPilih: (p: Produk) => void) {
  return function renderProduk({ item }: { item: Produk }) {
    return <KartuProduk item={item} onPilih={onPilih} />;
  };
}

export default function KatalogProduk({ data = PRODUK }: { data?: Produk[] }) {
  const onPilih = (p: Produk) => console.log("dipilih", p.id);
  return (
    <SafeAreaView style={styles.layar}>
      <Text style={styles.judul}>Katalog Produk</Text>
      <FlatList
        data={data}
        keyExtractor={(item) => item.id}
        renderItem={buatRenderItem(onPilih)}
        initialNumToRender={10}
        maxToRenderPerBatch={10}
        windowSize={5}
        ListEmptyComponent={
          <View style={styles.kosong}>
            <Text>Belum ada produk. Coba ubah kata kunci pencarian.</Text>
          </View>
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  layar: { flex: 1, backgroundColor: "#ffffff" },
  judul: { fontSize: 20, fontWeight: "700", padding: 16 },
  kartu: {
    minHeight: 48, // target sentuh minimum 48dp
    marginHorizontal: 16,
    marginVertical: 6,
    padding: 12,
    borderRadius: 10,
    backgroundColor: "#ffffff",
    // Bayangan iOS:
    shadowColor: "#000000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.15,
    shadowRadius: 4,
    // Bayangan Android:
    elevation: 3,
  },
  nama: { fontSize: 16, fontWeight: "600" },
  harga: { fontSize: 14, color: "#374151" },
  kosong: { padding: 24, alignItems: "center" },
});
