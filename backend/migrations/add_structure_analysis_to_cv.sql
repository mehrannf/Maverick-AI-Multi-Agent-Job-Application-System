-- Migration: Add structure_analysis field to CV model
-- Date: 2025-11-29
-- Purpose: Store deep structure analysis of uploaded CVs for perfect replication during tailoring

-- Add structure_analysis column to cvs table
ALTER TABLE cvs ADD COLUMN IF NOT EXISTS structure_analysis JSON;

-- Add comment explaining the field
COMMENT ON COLUMN cvs.structure_analysis IS 'Deep structure analysis of CV formatting, style, sections, and content patterns for perfect replication';

-- Create index for faster queries (optional, for performance)
-- CREATE INDEX IF NOT EXISTS idx_cvs_has_structure_analysis ON cvs ((structure_analysis IS NOT NULL));

-- Update existing CVs to have NULL structure_analysis (they will need to be re-uploaded for analysis)
-- No action needed - NULL is the default

COMMIT;

