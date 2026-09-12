package com.example.backend.services;

import com.example.backend.exceptions.ResourceNotFoundException;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.nio.file.Files;
import java.nio.file.Path;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class FileStorageServiceTest {

    @TempDir
    Path uploadDirectory;

    @Test
    void loadFileReturnsExistingReadableFile() throws Exception {
        Path image = Files.writeString(uploadDirectory.resolve("salon.jpg"), "image data");
        FileStorageService storage = new FileStorageService(uploadDirectory.toString());

        assertEquals(image.toAbsolutePath().normalize(), storage.loadFile("salon.jpg"));
    }

    @Test
    void loadFileThrowsNotFoundForMissingFile() {
        FileStorageService storage = new FileStorageService(uploadDirectory.toString());

        assertThrows(ResourceNotFoundException.class,
                () -> storage.loadFile("missing-image.jpg"));
    }

    @Test
    void loadFileRejectsPathsOutsideUploadDirectory() {
        FileStorageService storage = new FileStorageService(uploadDirectory.toString());

        assertThrows(IllegalArgumentException.class,
                () -> storage.loadFile("../outside.jpg"));
    }
}
