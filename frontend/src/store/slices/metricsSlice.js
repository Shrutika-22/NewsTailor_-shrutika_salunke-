import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { getMetricsAPI } from '../../api/feedAPI';

const initialState = {
  data: null,
  loading: false,
  error: null,
};

export const fetchMetricsThunk = createAsyncThunk(
  'metrics/fetchMetrics',
  async (days = 30, { rejectWithValue }) => {
    try {
      const response = await getMetricsAPI(days);
      return response.data.metrics;
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.message || 'Failed to load metrics.'
      );
    }
  }
);

const metricsSlice = createSlice({
  name: 'metrics',
  initialState,
  reducers: {
    clearMetrics(state) {
      state.data = null;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchMetricsThunk.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMetricsThunk.fulfilled, (state, action) => {
        state.loading = false;
        state.data = action.payload;
      })
      .addCase(fetchMetricsThunk.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const { clearMetrics } = metricsSlice.actions;
export default metricsSlice.reducer;
