import org.rocksdb.ColumnFamilyDescriptor;
import org.rocksdb.ColumnFamilyHandle;
import org.rocksdb.ColumnFamilyOptions;
import org.rocksdb.DBOptions;
import org.rocksdb.Options;
import org.rocksdb.ReadOptions;
import org.rocksdb.RocksDB;
import org.rocksdb.RocksIterator;

import java.io.BufferedOutputStream;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;

public class ExportTronAccounts {
    static {
        RocksDB.loadLibrary();
    }

    private static String hex(byte[] value, int max) {
        StringBuilder sb = new StringBuilder();
        int n = Math.min(value.length, max);
        for (int i = 0; i < n; i++) {
            sb.append(String.format("%02x", value[i] & 0xff));
        }
        if (value.length > max) {
            sb.append("...");
        }
        return sb.toString();
    }

    private static void usage() {
        System.err.println("usage:");
        System.err.println("  java -cp \"lib/rocksdbjni.jar;build\" ExportTronAccounts <account-db-dir> <out-raw20-bin> [limit]");
        System.err.println();
        System.err.println("example:");
        System.err.println("  java -cp \"lib/rocksdbjni.jar;build\" ExportTronAccounts D:\\tron_snapshot\\database\\account D:\\tron_address_book\\tron_accounts.raw20.bin");
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            usage();
            System.exit(1);
        }

        String dbDir = args[0];
        String outFile = args[1];
        long limit = args.length >= 3 ? Long.parseLong(args[2]) : Long.MAX_VALUE;

        if (!Files.isDirectory(Path.of(dbDir))) {
            throw new IllegalArgumentException("account db directory not found: " + dbDir);
        }
        Path outPath = Path.of(outFile).toAbsolutePath();
        if (outPath.getParent() != null) {
            Files.createDirectories(outPath.getParent());
        }

        Options options = new Options();
        options.setCreateIfMissing(false);
        options.setParanoidChecks(false);

        DBOptions dbOptions = new DBOptions();
        dbOptions.setCreateIfMissing(false);
        dbOptions.setParanoidChecks(false);
        dbOptions.setIncreaseParallelism(Math.max(1, Runtime.getRuntime().availableProcessors() / 2));

        ReadOptions readOptions = new ReadOptions();
        readOptions.setVerifyChecksums(false);
        readOptions.setFillCache(false);

        long total = 0;
        long exported = 0;
        long skipped = 0;
        Instant start = Instant.now();

        List<byte[]> cfNames = RocksDB.listColumnFamilies(options, dbDir);
        if (cfNames == null || cfNames.isEmpty()) {
            cfNames = new ArrayList<>();
            cfNames.add(RocksDB.DEFAULT_COLUMN_FAMILY);
        }

        System.out.println("account_db=" + Path.of(dbDir).toAbsolutePath());
        System.out.println("out_raw20=" + outPath);
        System.out.println("column_families:");
        for (byte[] cfName : cfNames) {
            System.out.println(" - " + new String(cfName, StandardCharsets.UTF_8));
        }

        List<ColumnFamilyDescriptor> descriptors = new ArrayList<>();
        for (byte[] cfName : cfNames) {
            descriptors.add(new ColumnFamilyDescriptor(cfName, new ColumnFamilyOptions()));
        }
        List<ColumnFamilyHandle> handles = new ArrayList<>();

        try (RocksDB db = RocksDB.openReadOnly(dbOptions, dbDir, descriptors, handles);
             BufferedOutputStream out = new BufferedOutputStream(new FileOutputStream(outFile), 8 * 1024 * 1024)) {
            try {
                System.out.println("rocksdb.estimate-num-keys=" + db.getProperty("rocksdb.estimate-num-keys"));
            } catch (Exception ignored) {
                System.out.println("rocksdb.estimate-num-keys=unknown");
            }

            for (int cfIndex = 0; cfIndex < handles.size(); cfIndex++) {
                String cfName = new String(cfNames.get(cfIndex), StandardCharsets.UTF_8);
                try (RocksIterator it = db.newIterator(handles.get(cfIndex), readOptions)) {
                    for (it.seekToFirst(); it.isValid() && total < limit; it.next()) {
                        byte[] key = it.key();
                        if (total < 10) {
                            System.out.println("sample cf=" + cfName + " key_len=" + key.length + " key_hex=" + hex(key, 32));
                        }

                        if (key.length == 21 && (key[0] & 0xff) == 0x41) {
                            out.write(key, 1, 20);
                            exported++;
                        } else if (key.length == 20) {
                            out.write(key);
                            exported++;
                        } else {
                            skipped++;
                        }

                        total++;
                        if (total % 1_000_000 == 0) {
                            Duration elapsed = Duration.between(start, Instant.now());
                            double seconds = Math.max(1e-9, elapsed.toMillis() / 1000.0);
                            System.out.printf("seen=%d exported=%d skipped=%d speed=%.0f_keys/s elapsed=%s%n",
                                    total, exported, skipped, total / seconds, elapsed);
                        }
                    }
                    it.status();
                }
                if (total >= limit) {
                    break;
                }
            }
        } finally {
            for (ColumnFamilyHandle handle : handles) {
                handle.close();
            }
            dbOptions.close();
            options.close();
            readOptions.close();
        }

        Duration elapsed = Duration.between(start, Instant.now());
        System.out.printf("done seen=%d exported=%d skipped=%d out=%s elapsed=%s%n",
                total, exported, skipped, outPath, elapsed);
    }
}
