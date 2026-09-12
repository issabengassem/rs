package com.example.backend.services;

import com.example.backend.exceptions.ResourceNotFoundException;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;
import lombok.extern.slf4j.Slf4j;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.UUID;

@Service
@Slf4j
public class FileStorageService {

    private final Path fileStorageLocation;
    
    @Value("${cloudinary.enabled:false}")
    private boolean cloudinaryEnabled;

    @Autowired(required = false)
    private CloudinaryService cloudinaryService;

    public FileStorageService(@Value("${file.upload-dir:uploads/salons}") String uploadDir) {
        this.fileStorageLocation = Paths.get(uploadDir)
                .toAbsolutePath().normalize();

        try {
            Files.createDirectories(this.fileStorageLocation);
        } catch (Exception ex) {
            throw new RuntimeException("Could not create the directory where the uploaded files will be stored.", ex);
        }
    }

    public String storeFile(MultipartFile file) {
        // Use Cloudinary if enabled
        if (cloudinaryEnabled && cloudinaryService != null) {
            try {
                return cloudinaryService.uploadFile(file, "salons");
            } catch (RuntimeException ex) {
                log.warn("Cloudinary upload failed. Falling back to local salon image storage: {}", ex.getMessage());
            }
        }
        
        // Otherwise use local storage
        return storeFileLocally(file);
    }
    
    private String storeFileLocally(MultipartFile file) {
        // Normalize file name
        String originalFileName = StringUtils.cleanPath(file.getOriginalFilename());

        try {
            // Check if the file's name contains invalid characters
            if (originalFileName.contains("..")) {
                throw new RuntimeException("Sorry! Filename contains invalid path sequence " + originalFileName);
            }

            // Generate unique filename
            String fileExtension = "";
            if (originalFileName.contains(".")) {
                fileExtension = originalFileName.substring(originalFileName.lastIndexOf("."));
            }
            String newFileName = UUID.randomUUID().toString() + fileExtension;

            // Copy file to the target location (Replacing existing file with the same name)
            Path targetLocation = this.fileStorageLocation.resolve(newFileName);
            Files.copy(file.getInputStream(), targetLocation, StandardCopyOption.REPLACE_EXISTING);

            return newFileName;
        } catch (IOException ex) {
            throw new RuntimeException("Could not store file " + originalFileName + ". Please try again!", ex);
        }
    }

    public void deleteFile(String fileName) {
        // Use Cloudinary if enabled and fileName is a URL
        if (cloudinaryEnabled && cloudinaryService != null && fileName != null && fileName.startsWith("http")) {
            cloudinaryService.deleteFile(fileName);
            return;
        }
        
        // Otherwise delete from local storage
        try {
            Path filePath = this.fileStorageLocation.resolve(fileName).normalize();
            Files.deleteIfExists(filePath);
        } catch (IOException ex) {
            throw new RuntimeException("Could not delete file " + fileName, ex);
        }
    }

    public Path loadFile(String fileName) {
        Path filePath = this.fileStorageLocation.resolve(fileName).normalize();

        if (!filePath.startsWith(this.fileStorageLocation)) {
            throw new IllegalArgumentException("Invalid file path");
        }

        if (!Files.isRegularFile(filePath) || !Files.isReadable(filePath)) {
            throw new ResourceNotFoundException("File not found: " + fileName);
        }

        return filePath;
    }
}
