import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Genera el archivo de referencias de direcciones virtuales para la multiplicacion de matrices.
 *
 * Uso:
 * java ReferenciaGenerator <NF1> <NC1> <NF2> <NC2> <tamPaginaBytes> <archivoSalida>
 */
public class ReferenciaGenerator {
    private static final int INT_BYTES = 4;

    public static void main(String[] args) throws IOException {
        if (args.length != 6) {
            System.out.println("Uso: java ReferenciaGenerator <NF1> <NC1> <NF2> <NC2> <tamPaginaBytes> <archivoSalida>");
            return;
        }

        int nf1 = Integer.parseInt(args[0]);
        int nc1 = Integer.parseInt(args[1]);
        int nf2 = Integer.parseInt(args[2]);
        int nc2 = Integer.parseInt(args[3]);
        int tp = Integer.parseInt(args[4]);
        Path out = Path.of(args[5]);

        validate(nf1, nc1, nf2, nc2, tp);

        long sizeM1 = bytesForMatrix(nf1, nc1);
        long sizeM2 = bytesForMatrix(nf2, nc2);
        long sizeM3 = bytesForMatrix(nf1, nc2);

        long baseM1 = 0;
        long baseM2 = baseM1 + sizeM1;
        long baseM3 = baseM2 + sizeM2;

        long totalBytes = sizeM1 + sizeM2 + sizeM3;
        long np = ceilDiv(totalBytes, tp);
        long nr = (long) nf1 * nc2 * ((long) 2 * nc1 + 1);

        Path parent = out.getParent();
        if (parent != null) {
            Files.createDirectories(parent);
        }

        try (BufferedWriter writer = Files.newBufferedWriter(out, StandardCharsets.UTF_8)) {
            writer.write("TP=" + tp);
            writer.newLine();
            writer.write("NF1=" + nf1);
            writer.newLine();
            writer.write("NC1=" + nc1);
            writer.newLine();
            writer.write("NF2=" + nf2);
            writer.newLine();
            writer.write("NC2=" + nc2);
            writer.newLine();
            writer.write("NR=" + nr);
            writer.newLine();
            writer.write("NP=" + np);
            writer.newLine();

            for (int i = 0; i < nf1; i++) {
                for (int j = 0; j < nc2; j++) {
                    for (int k = 0; k < nc1; k++) {
                        long addrM1 = baseM1 + linearIndex(i, k, nc1) * INT_BYTES;
                        writeRef(writer, "M1", i, k, addrM1, tp);

                        long addrM2 = baseM2 + linearIndex(k, j, nc2) * INT_BYTES;
                        writeRef(writer, "M2", k, j, addrM2, tp);
                    }
                    long addrM3 = baseM3 + linearIndex(i, j, nc2) * INT_BYTES;
                    writeRef(writer, "M3", i, j, addrM3, tp);
                }
            }
        }

        System.out.println("Archivo generado: " + out.toAbsolutePath());
    }

    private static void validate(int nf1, int nc1, int nf2, int nc2, int tp) {
        if (nf1 <= 0 || nc1 <= 0 || nf2 <= 0 || nc2 <= 0) {
            throw new IllegalArgumentException("Las dimensiones deben ser positivas.");
        }
        if (nc1 != nf2) {
            throw new IllegalArgumentException("Dimensiones incompatibles: NC1 debe ser igual a NF2.");
        }
        if (tp <= 0) {
            throw new IllegalArgumentException("El tamano de pagina debe ser positivo.");
        }
    }

    private static long bytesForMatrix(int rows, int cols) {
        return (long) rows * cols * INT_BYTES;
    }

    private static long linearIndex(int row, int col, int numCols) {
        return (long) row * numCols + col;
    }

    private static void writeRef(BufferedWriter writer, String matrix, int i, int j, long virtualAddress, int pageSize)
            throws IOException {
        long page = virtualAddress / pageSize;
        long offset = virtualAddress % pageSize;
        writer.write("[" + matrix + "-" + i + "-" + j + "]," + page + "," + offset);
        writer.newLine();
    }

    private static long ceilDiv(long value, long divisor) {
        return (value + divisor - 1) / divisor;
    }
}
