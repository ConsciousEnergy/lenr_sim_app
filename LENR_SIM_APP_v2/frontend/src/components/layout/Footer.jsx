import React from 'react';
import { Box, Container, Typography, Link, Divider } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';
import LanguageIcon from '@mui/icons-material/Language';
import VersionCoherenceNotice from '../VersionCoherenceNotice';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <Box
      component="footer"
      data-testid="site-footer"
      sx={{
        py: 3,
        px: 2,
        mt: 'auto',
        backgroundColor: (theme) =>
          theme.palette.mode === 'light'
            ? theme.palette.grey[200]
            : theme.palette.grey[800],
        position: 'relative',
        zIndex: 10,
        marginTop: 3,
      }}
    >
      <Container maxWidth="lg">
        <Divider sx={{ mb: 2 }} />
        <Box
          sx={{
            display: 'flex',
            flexDirection: { xs: 'column', md: 'row' },
            justifyContent: 'space-between',
            alignItems: 'center',
            gap: { xs: 2, md: 0 },
          }}
        >
          <Typography variant="body2" color="text.secondary" align="center">
            © {currentYear} Conscious Energy | LENR Simulation App
          </Typography>

          <Box sx={{ display: 'flex', gap: 2 }}>
            <Link
              href="https://www.conscious.energy"
              target="_blank"
              rel="noopener noreferrer"
              color="text.secondary"
              underline="hover"
              sx={{ display: 'flex', alignItems: 'center' }}
            >
              <LanguageIcon fontSize="small" sx={{ mr: 0.5 }} />
              Website
            </Link>
            <Link
              href="mailto:diadon@conscious.energy"
              color="text.secondary"
              underline="hover"
              sx={{ display: 'flex', alignItems: 'center' }}
            >
              Email feedback
            </Link>
            <Link
              component={RouterLink}
              to="/documentation"
              color="text.secondary"
              underline="hover"
            >
              Documentation
            </Link>
          </Box>

          <Box
            data-testid="footer-runtime-strip"
            sx={{ maxWidth: { xs: '100%', md: 420 } }}
          >
            <VersionCoherenceNotice placement="footer" />
          </Box>
        </Box>
      </Container>
    </Box>
  );
};

export default Footer;
