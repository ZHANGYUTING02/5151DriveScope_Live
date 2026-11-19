package com.drivescope.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "drivescope")
public record StorageProperties(String storageRoot, long temporaryRetentionHours, String corsOrigin, long maxUploadBytes) {}
