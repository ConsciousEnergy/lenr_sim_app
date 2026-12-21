import React, { useState, useEffect } from 'react';
import { 
  Container,
  Paper, 
  Typography, 
  Box, 
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  Stack,
  Avatar,
  LinearProgress,
  Alert,
  AlertTitle,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  useTheme,
  useMediaQuery,
  alpha,
  Fade,
  Grow
} from '@mui/material';
import DashboardSystemStatusCard from '../components/dashboard/DashboardSystemStatusCard';
import ResearchStart from '../components/dashboard/ResearchStart';
import Grid from '@mui/material/Grid';
import { styled } from '@mui/material/styles';
import { useNavigate } from 'react-router-dom';
import TheoryTestbedCard from '../components/physics/TheoryTestbedCard';

// Icons
import BubbleChartIcon from '@mui/icons-material/BubbleChart';
import TuneIcon from '@mui/icons-material/Tune';
import AssessmentIcon from '@mui/icons-material/Assessment';
import HubIcon from '@mui/icons-material/Hub';
import MemoryIcon from '@mui/icons-material/Memory';
import DocumentationIcon from '@mui/icons-material/MenuBook';
import SettingsIcon from '@mui/icons-material/Settings';
import TeamIcon from '@mui/icons-material/Groups';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import GitHubIcon from '@mui/icons-material/GitHub';
import EmailIcon from '@mui/icons-material/Email';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
// import PendingIcon from '@mui/icons-material/Pending'; // Not currently used
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import { FEEDBACK_EMAIL, PUBLIC_GITHUB_MAIN } from '../config/publicLinks';

// Styled Components
const HeroSection = styled(Box)(({ theme }) => ({
  background: `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.primary.dark} 100%)`,
  color: theme.palette.primary.contrastText,
  padding: theme.spacing(8, 0, 6),
  borderRadius: theme.shape.borderRadius * 2,
  marginBottom: theme.spacing(4),
  position: 'relative',
  overflow: 'hidden',
  '&::before': {
    content: '""',
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'url("data:image/svg+xml,%3Csvg width="60" height="60" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg"%3E%3Cg fill="none" fill-rule="evenodd"%3E%3Cg fill="%23ffffff" fill-opacity="0.05"%3E%3Cpath d="M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z"/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")',
    opacity: 0.1
  }
}));

const QuickActionCard = styled(Card)(({ theme }) => ({
  height: '100%',
  display: 'flex',
  flexDirection: 'column',
  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
  cursor: 'pointer',
  border: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
  '&:hover': {
    transform: 'translateY(-4px)',
    boxShadow: theme.shadows[8],
    borderColor: theme.palette.primary.main,
    '& .MuiAvatar-root': {
      transform: 'scale(1.1)',
    }
  }
}));

const StatusCard = styled(Paper)(({ theme }) => ({
  padding: theme.spacing(2),
  background: alpha(theme.palette.background.paper, 0.8),
  backdropFilter: 'blur(10px)',
  border: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
}));

const FeatureChip = styled(Chip)(({ theme }) => ({
  margin: theme.spacing(0.75),
  fontWeight: 600,
  background: alpha(theme.palette.background.paper, 0.95),
  color: theme.palette.primary.main,
  border: `1px solid ${alpha(theme.palette.divider, 0.3)}`,
  '& .MuiChip-icon': {
    color: theme.palette.primary.main
  }
}));

const MemoryIndicator = styled(Box)(({ theme }) => ({
  position: 'fixed',
  bottom: theme.spacing(2),
  right: theme.spacing(2),
  padding: theme.spacing(1, 2),
  borderRadius: theme.shape.borderRadius,
  background: alpha(theme.palette.background.paper, 0.95),
  backdropFilter: 'blur(10px)',
  boxShadow: theme.shadows[4],
  zIndex: 1000,
}));

// Primary first-visit cards: named Unified case, then Analytics for literature.
const primaryActions = [
  {
    id: 'unified-theory',
    title: 'Unified LENR Theory',
    description: 'Run a named case, then read the model result and literature comparison on the first-result card',
    icon: <HubIcon />,
    colorKey: 'primary',
    path: '/unified-theory',
    status: 'new'
  },
  {
    id: 'analytics',
    title: 'Analytics',
    description: 'Compare saved model runs with literature baselines. Scores are not laboratory posteriors.',
    icon: <AssessmentIcon />,
    colorKey: 'error',
    path: '/analytics',
    status: 'ready'
  }
];

// Peer simulations stay available; they are not the first-visit path.
const advancedActions = [
  {
    id: 'quantum-tunneling',
    title: 'Quantum Tunneling',
    description: 'Analyze quantum mechanical tunneling effects',
    icon: <TuneIcon />,
    colorKey: 'warning',
    path: '/quantum-tunneling',
    status: 'ready'
  },
  {
    id: 'bubble-fusion',
    title: 'Bubble Fusion',
    description: 'Simulate sonofusion and acoustic cavitation phenomena',
    icon: <BubbleChartIcon />,
    colorKey: 'info',
    path: '/bubble-fusion',
    status: 'beta'
  }
  // Legacy simulations (LENR, Fusion) hidden from dashboard - access via direct URL if needed
];

function DashboardNew() {
  const theme = useTheme();
  const showMemoryIndicator = useMediaQuery(theme.breakpoints.up('md'));
  const navigate = useNavigate();
  const [_loading, setLoading] = useState(false);
  const [memoryUsage, setMemoryUsage] = useState({ used: 0, total: 4 });

  useEffect(() => {
    // Simulate memory usage updates
    const interval = setInterval(() => {
      if (performance.memory) {
        setMemoryUsage({
          used: (performance.memory.usedJSHeapSize / 1048576).toFixed(0),
          total: (performance.memory.jsHeapSizeLimit / 1048576).toFixed(0)
        });
      }
    }, 5000);
    
    return () => clearInterval(interval);
  }, []);

  const handleActionClick = (path) => {
    setLoading(true);
    navigate(path);
    setLoading(false);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      {/* Hero Section */}
      <Fade in={true} timeout={600}>
        <HeroSection>
          <Container maxWidth="lg">
            <Grid container spacing={4} alignItems="center">
              <Grid size={{ xs: 12, md: 8 }}>
                <Box
                  sx={{
                    display: 'flex',
                    flexDirection: { xs: 'column', sm: 'row' },
                    alignItems: { xs: 'flex-start', sm: 'center' },
                    gap: { xs: 1.5, sm: 3 },
                    mb: 2,
                  }}
                >
                  <Box
                    component="img"
                    src="/images/ce-logo.png"
                    alt="Conscious Energy Logo"
                    sx={{
                      width: { xs: 64, sm: 80 },
                      height: { xs: 64, sm: 80 },
                      borderRadius: 2,
                      boxShadow: '0 4px 20px rgba(0,0,0,0.3)',
                      backgroundColor: 'rgba(255,255,255,0.95)',
                      padding: '4px',
                      flexShrink: 0,
                    }}
                  />
                  <Typography
                    variant="h3"
                    component="h1"
                    sx={{ fontWeight: 700, fontSize: { xs: '1.75rem', sm: '2.5rem', md: '3rem' } }}
                  >
                    LENR Simulation Platform
                  </Typography>
                </Box>
                <Typography variant="h6" sx={{ mb: 3, opacity: 0.9 }}>
                  Run a named case. Then read the model result, literature comparison, and remaining open questions.
                </Typography>
                <Stack direction="row" spacing={2.5} flexWrap="wrap" sx={{ rowGap: 1.5 }}>
                  <FeatureChip label="Named case" icon={<CheckCircleIcon />} />
                  <FeatureChip label="Model result" icon={<CheckCircleIcon />} />
                  <FeatureChip label="Literature comparison" icon={<CheckCircleIcon />} />
                  <FeatureChip label="Open questions" icon={<CheckCircleIcon />} />
                </Stack>
                <Box sx={{ mt: 4 }}>
                  <Button 
                    variant="contained"
                    size="large"
                    startIcon={<PlayArrowIcon />}
                    sx={{ 
                      mr: 2,
                      background: 'white',
                      color: theme.palette.primary.main,
                      '&:hover': {
                        background: alpha(theme.palette.common.white, 0.9),
                      }
                    }}
                    onClick={() => handleActionClick('/unified-theory')}
                  >
                    Run a named case
                  </Button>
                  <Button 
                    variant="outlined"
                    size="large"
                    startIcon={<DocumentationIcon />}
                    sx={{ 
                      borderColor: 'white',
                      color: 'white',
                      '&:hover': {
                        borderColor: 'white',
                        background: alpha(theme.palette.common.white, 0.1),
                      }
                    }}
                    onClick={() => handleActionClick('/documentation')}
                  >
                    Documentation
                  </Button>
                </Box>
              </Grid>
              <Grid size={{ xs: 12, md: 4 }}>
                <StatusCard elevation={3} component="section" aria-label="System status">
                  <Typography variant="subtitle2" color="textSecondary" gutterBottom>
                    System Status
                  </Typography>
                  <DashboardSystemStatusCard />
                </StatusCard>
              </Grid>
            </Grid>
          </Container>
        </HeroSection>
      </Fade>

      {/* Quick Actions Grid */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h5" gutterBottom sx={{ mb: 3, fontWeight: 600 }}>
          Quick Actions
        </Typography>
        <Grid container spacing={3}>
          {primaryActions.map((action, index) => (
            <Grow in={true} timeout={300 + index * 100} key={action.id}>
              <Grid size={{ xs: 12, sm: 6, md: 6 }}>
                <QuickActionCard 
                  onClick={() => handleActionClick(action.path)}
                  elevation={1}
                  aria-label={action.title}
                >
                  <CardContent sx={{ flexGrow: 1 }}>
                    <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 2 }}>
                      <Avatar 
                        sx={{ 
                          bgcolor: alpha(theme.palette[action.colorKey].main, 0.1),
                          color: theme.palette[action.colorKey].main,
                          transition: 'transform 0.3s',
                        }}
                      >
                        {action.icon}
                      </Avatar>
                      {action.status === 'beta' && (
                        <Chip 
                          label="BETA" 
                          size="small" 
                          sx={{ ml: 'auto' }}
                          color="warning"
                        />
                      )}
                      {action.status === 'new' && (
                        <Chip 
                          label="NEW" 
                          size="small" 
                          sx={{ ml: 'auto' }}
                          color="primary"
                        />
                      )}
                    </Box>
                    <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                      {action.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {action.description}
                    </Typography>
                  </CardContent>
                  <CardActions>
                    <Button 
                      fullWidth 
                      endIcon={<ArrowForwardIcon />}
                      sx={{ color: theme.palette[action.colorKey].main }}
                    >
                      Launch
                    </Button>
                  </CardActions>
                </QuickActionCard>
              </Grid>
            </Grow>
          ))}
        </Grid>
      </Box>

      <ResearchStart />

      <Accordion
        disableGutters
        TransitionProps={{ unmountOnExit: true }}
        sx={{ mb: 4 }}
        data-testid="dashboard-advanced-tools"
      >
        <AccordionSummary
          expandIcon={<ExpandMoreIcon />}
          aria-controls="dashboard-advanced-tools-content"
          id="dashboard-advanced-tools-header"
        >
          <Typography variant="h5" sx={{ fontWeight: 600 }}>
            More simulations
          </Typography>
        </AccordionSummary>
        <AccordionDetails id="dashboard-advanced-tools-content">
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Quantum Tunneling, Bubble Fusion, and the 30-theory Testbed stay available here.
            They are not the first-visit researcher path.
          </Typography>
          <Grid container spacing={3} sx={{ mb: 3 }}>
            {advancedActions.map((action) => (
              <Grid size={{ xs: 12, sm: 6, md: 4 }} key={action.id}>
                <QuickActionCard
                  onClick={() => handleActionClick(action.path)}
                  elevation={1}
                  aria-label={action.title}
                >
                  <CardContent sx={{ flexGrow: 1 }}>
                    <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 2 }}>
                      <Avatar
                        sx={{
                          bgcolor: alpha(theme.palette[action.colorKey].main, 0.1),
                          color: theme.palette[action.colorKey].main,
                          transition: 'transform 0.3s',
                        }}
                      >
                        {action.icon}
                      </Avatar>
                      {action.status === 'beta' && (
                        <Chip
                          label="BETA"
                          size="small"
                          sx={{ ml: 'auto' }}
                          color="warning"
                        />
                      )}
                    </Box>
                    <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                      {action.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {action.description}
                    </Typography>
                  </CardContent>
                  <CardActions>
                    <Button
                      fullWidth
                      endIcon={<ArrowForwardIcon />}
                      sx={{ color: theme.palette[action.colorKey].main }}
                    >
                      Launch
                    </Button>
                  </CardActions>
                </QuickActionCard>
              </Grid>
            ))}
          </Grid>
          <Typography variant="h5" gutterBottom sx={{ mb: 2, fontWeight: 600 }}>
            Theory Testbed
          </Typography>
          <TheoryTestbedCard />
        </AccordionDetails>
      </Accordion>

      {/* Recent Activity / Info Section */}
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 8 }}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
              Getting Started
            </Typography>
            <Stack spacing={2}>
              <Alert severity="info" icon={<InfoOutlinedIcon />}>
                <AlertTitle>First visit</AlertTitle>
                Public research preview. Model outputs only, not laboratory measurements. EQ-OPEN stay OPEN.
              </Alert>
              <Box>
                <Typography variant="subtitle2" gutterBottom>Researcher path:</Typography>
                <Stack spacing={1} sx={{ ml: 2 }} data-testid="dashboard-researcher-path">
                  <Typography variant="body2" color="text.secondary">
                    <strong>1. Case</strong> — Pick a named preset on Unified Theory, then Run.
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>2. Result</strong> — Read the first-result card. This is a modelled scenario estimate, not a laboratory measurement.
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>3. Literature</strong> — Compare model watts with Miles, Kasagi, or McKubre when associated. Literature Q stays literature.
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>4. Open Questions</strong> — Five EQ-OPEN rows, still OPEN, plus what the next lab still needs.
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Theory Paper is the manuscript reference after a result. Quantum Tunneling, Bubble Fusion, and the 30-theory Testbed stay under More simulations.
                  </Typography>
                </Stack>
              </Box>
            </Stack>
          </Paper>
        </Grid>
        <Grid size={{ xs: 12, md: 4 }}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
              Resources
            </Typography>
            <Stack spacing={2}>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<DocumentationIcon />}
                onClick={() => handleActionClick('/documentation')}
              >
                Documentation
              </Button>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<TeamIcon />}
                onClick={() => handleActionClick('/team')}
              >
                About Team
              </Button>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<SettingsIcon />}
                onClick={() => handleActionClick('/settings')}
              >
                Settings
              </Button>
              <Divider />
              <Button
                fullWidth
                variant="text"
                startIcon={<GitHubIcon />}
                href={PUBLIC_GITHUB_MAIN}
                target="_blank"
                rel="noopener noreferrer"
              >
                Source on GitHub
              </Button>
              <Button
                fullWidth
                variant="text"
                startIcon={<EmailIcon />}
                href={FEEDBACK_EMAIL}
              >
                Email feedback
              </Button>
            </Stack>
          </Paper>
        </Grid>
      </Grid>

      {/* Memory Status Indicator */}
      {performance.memory && showMemoryIndicator && (
        <MemoryIndicator>
          <Stack direction="row" spacing={2} alignItems="center">
            <MemoryIcon fontSize="small" color="action" />
            <Box>
              <Typography variant="caption" display="block" color="textSecondary">
                Memory Status
              </Typography>
              <Typography variant="body2">
                {memoryUsage.used} MB / {memoryUsage.total} MB
              </Typography>
            </Box>
            <Box sx={{ width: 100 }}>
              <LinearProgress 
                variant="determinate" 
                value={(memoryUsage.used / memoryUsage.total) * 100}
                sx={{ borderRadius: 1 }}
                aria-label="Memory usage"
              />
            </Box>
          </Stack>
        </MemoryIndicator>
      )}
    </Container>
  );
}

export default DashboardNew;
