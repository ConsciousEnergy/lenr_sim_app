import React, { useState } from 'react';
import PropTypes from 'prop-types';
import {
  Button,
  Divider,
  ListItemIcon,
  ListItemText,
  Menu,
  MenuItem,
  Tooltip,
} from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';
import PhotoCameraIcon from '@mui/icons-material/PhotoCamera';
import ShareIcon from '@mui/icons-material/Share';
import SaveIcon from '@mui/icons-material/Save';
import ArrowDropDownIcon from '@mui/icons-material/ArrowDropDown';
import { TRAJECTORY_CSV_TOOLTIP } from '../../utils/pressureReportingLabels';

export default function UnifiedExportMenu({
  disabled,
  hasCommittedRun,
  honestyBusy,
  onExportSummaryCsv,
  onExportTrajectoryCsv,
  onExportUnifiedJson,
  onSaveThisRun,
  onShareLink,
  onScreenshot,
  onBenchmarkPack,
}) {
  const [anchor, setAnchor] = useState(null);
  const open = Boolean(anchor);

  const close = () => setAnchor(null);

  const runOrClose = (fn) => () => {
    close();
    fn?.();
  };

  return (
    <>
      <Tooltip title="Named exports for the committed integrated run">
        <span style={{ display: 'block', width: '100%' }}>
          <Button
            variant="outlined"
            size="small"
            fullWidth
            endIcon={<ArrowDropDownIcon />}
            startIcon={<DownloadIcon />}
            disabled={disabled}
            onClick={(event) => setAnchor(event.currentTarget)}
            aria-haspopup="menu"
            aria-expanded={open ? 'true' : undefined}
            aria-controls={open ? 'unified-export-menu' : undefined}
            data-testid="unified-export-menu-button"
          >
            Export
          </Button>
        </span>
      </Tooltip>
      <Menu
        id="unified-export-menu"
        anchorEl={anchor}
        open={open}
        onClose={close}
        slotProps={{ paper: { sx: { minWidth: 280 } } }}
      >
        <MenuItem
          disabled={!hasCommittedRun}
          onClick={runOrClose(onSaveThisRun)}
          data-testid="unified-export-save-run"
        >
          <ListItemIcon>
            <SaveIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText primary="Save this bubble run" secondary="Frozen request + response + sample" />
        </MenuItem>
        <MenuItem
          disabled={!hasCommittedRun}
          onClick={runOrClose(onExportSummaryCsv)}
          data-testid="unified-export-summary-csv"
        >
          <ListItemIcon>
            <DownloadIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText
            primary="Export timeline"
            secondary="50-row summary with unrounded time_s"
          />
        </MenuItem>
        <MenuItem
          disabled={!hasCommittedRun}
          onClick={runOrClose(onExportTrajectoryCsv)}
          data-testid="unified-export-trajectory-csv"
        >
          <ListItemIcon>
            <DownloadIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText primary="Retained trajectory CSV" secondary={TRAJECTORY_CSV_TOOLTIP} />
        </MenuItem>
        <MenuItem
          disabled={!hasCommittedRun || honestyBusy}
          onClick={runOrClose(onExportUnifiedJson)}
          data-testid="unified-export-model-json"
        >
          <ListItemIcon>
            <DownloadIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText
            primary="Unified model JSON"
            secondary="Separate calculation, not the bubble archive"
          />
        </MenuItem>
        <Divider />
        <MenuItem
          disabled={!hasCommittedRun}
          onClick={runOrClose(onShareLink)}
          data-testid="unified-export-share-link"
        >
          <ListItemIcon>
            <ShareIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText primary="Copy share link" secondary="Committed run snapshot URL" />
        </MenuItem>
        <MenuItem onClick={runOrClose(onScreenshot)} data-testid="unified-export-screenshot">
          <ListItemIcon>
            <PhotoCameraIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText primary="Screenshot PNG" secondary="Active visualization renderer" />
        </MenuItem>
        <MenuItem
          disabled={honestyBusy}
          onClick={runOrClose(onBenchmarkPack)}
          data-testid="unified-export-benchmark-pack"
        >
          <ListItemIcon>
            <DownloadIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText primary="P1–P6 benchmark pack (zip)" />
        </MenuItem>
      </Menu>
    </>
  );
}

UnifiedExportMenu.propTypes = {
  disabled: PropTypes.bool,
  hasCommittedRun: PropTypes.bool,
  honestyBusy: PropTypes.bool,
  onExportSummaryCsv: PropTypes.func.isRequired,
  onExportTrajectoryCsv: PropTypes.func.isRequired,
  onExportUnifiedJson: PropTypes.func.isRequired,
  onSaveThisRun: PropTypes.func.isRequired,
  onShareLink: PropTypes.func.isRequired,
  onScreenshot: PropTypes.func.isRequired,
  onBenchmarkPack: PropTypes.func.isRequired,
};