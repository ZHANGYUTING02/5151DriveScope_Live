package com.drivescope.dto;
import com.drivescope.domain.*;
import java.time.Instant;
import java.util.UUID;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
public final class AssetDtos {
    private AssetDtos() {}
    public record AssetView(UUID id, String originalName, String contentType, long sizeBytes, AssetType type,
                            AssetScope scope, String datasetVersion, String sceneToken, String ownerName,
                            String organization, UUID vehicleId, String vehicleCode, Instant createdAt, Instant expiresAt) {
        public static AssetView from(MediaAsset asset) {
            String ownerName = asset.getOwner() == null ? "System built-in" : asset.getOwner().getDisplayName();
            return new AssetView(asset.getId(), asset.getOriginalName(), asset.getContentType(), asset.getSizeBytes(),
                    asset.getType(), asset.getScope(), asset.getDatasetVersion(), asset.getSceneToken(), ownerName,
                    asset.getOrganization(), asset.getVehicle() == null ? null : asset.getVehicle().getId(),
                    asset.getVehicle() == null ? null : asset.getVehicle().getVehicleCode(),
                    asset.getCreatedAt(), asset.getExpiresAt());
        }
    }
    public record CreateJobRequest(UUID assetId, String modelKey) {}
    public record JobView(UUID id, UUID assetId, String assetName, JobStatus status, String modelKey, String modelVersion,
                          String requestedBy, String organization, String resultJson, String outputUrl,
                          String errorMessage, Instant createdAt, Instant completedAt) {
        public static JobView from(AnalysisJob job) { return from(job, null); }
        public static JobView from(AnalysisJob job, AppUser viewer) {
            boolean driver = viewer != null && viewer.getRole() == UserRole.DRIVER;
            String result = job.getResultJson();
            if (driver && result != null) try { var node = (ObjectNode)new ObjectMapper().readTree(result); node.remove("modelVersion"); node.remove("mode"); if (node.path("llm").isObject()) { var llm=(ObjectNode)node.path("llm"); llm.remove("provider"); llm.remove("model"); llm.remove("requestedModel"); } result = node.toString(); } catch (Exception ignored) { result = null; }
            return new JobView(job.getId(), job.getAsset().getId(), job.getAsset().getOriginalName(),
                    job.getStatus(), driver ? null : job.getModelKey(), driver ? null : job.getModelVersion(), job.getRequestedBy().getDisplayName(),
                    job.getAsset().getOrganization(), result,
                    job.getOutputRelativePath() == null ? null : "/api/files/jobs/" + job.getId(),
                    job.getErrorMessage(), job.getCreatedAt(), job.getCompletedAt());
        }
    }
}
