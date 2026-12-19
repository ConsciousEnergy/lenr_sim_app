import React from 'react';
import PropTypes from 'prop-types';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import { formatSci, missLabel } from '../../utils/tscPaperBenchmarkFormat';

export default function TscPaperBenchmarkMissTable({ title, rows, testId }) {
  return (
    <TableContainer sx={{ mb: 2, overflowX: 'auto' }} data-testid={testId}>
      <Typography variant="subtitle2" component="h2" sx={{ mb: 0.5 }}>
        {title}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.5 }}>
        Misses stay recorded. They are not labelled as successful reproductions.
      </Typography>
      <Table size="small" aria-label={title}>
        <TableHead>
          <TableRow>
            <TableCell>Comparison</TableCell>
            <TableCell>Paper</TableCell>
            <TableCell>Computed</TableCell>
            <TableCell>Status</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {(rows || []).map((row) => (
            <TableRow key={row.id} data-testid={`${testId}-${row.id}`}>
              <TableCell>{row.id}</TableCell>
              <TableCell>{typeof row.paper_value === 'number' ? formatSci(row.paper_value) : String(row.paper_value)}</TableCell>
              <TableCell>{typeof row.computed === 'number' ? formatSci(row.computed) : String(row.computed)}</TableCell>
              <TableCell>
                <Typography
                  variant="body2"
                  color={String(row.status_label || '').includes('recorded miss') ? 'error' : 'text.secondary'}
                >
                  {missLabel(row)}
                </Typography>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}

TscPaperBenchmarkMissTable.propTypes = {
  title: PropTypes.string.isRequired,
  rows: PropTypes.arrayOf(PropTypes.object),
  testId: PropTypes.string.isRequired,
};
