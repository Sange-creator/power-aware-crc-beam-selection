% kathmandu_raytrace.m
% SIMULATED DATA, NOT MEASURED. Pilot: one tower, one street segment, 20 positions.
% Produces 64 beam powers per position, in the same shape as the DeepSense data.
% Untested: written without access to MATLAB. Run step by step and check each output.
%
% Needs: Communications Toolbox (siteviewer, txsite, rxsite, propagationModel, raytrace).
% Inputs you must set below: the .osm file and every coordinate marked SET.

%% 0. Check toolbox
assert(license("test", "Communication_Toolbox") == 1, ...
    "Communications Toolbox is not available on this licence.");

%% 1. Settings (all assumptions are recorded in the output metadata)
osmFile   = "durbar_marg.osm";   % SET: small export from openstreetmap.org (Export button)
fc        = 60e9;                % match DeepSense (60 GHz)
nAnt      = 16;                  % ASSUMPTION: 16-element uniform linear array
nBeams    = 64;                  % 64-beam codebook
beamAzDeg = linspace(-60, 60, nBeams);  % ASSUMPTION: beam centres over +/-60 degrees

txLat = 27.7100; txLon = 85.3170;       % SET: hypothetical tower position (pick on the map)
txHeight = 10;                          % metres above ground, ASSUMPTION
yawDeg = 0;                             % SET: direction the array faces, MATLAB azimuth
                                        % convention (degrees counterclockwise from east)
routeStart = [27.7090 85.3175];         % SET: start of street segment [lat lon]
routeEnd   = [27.7120 85.3178];         % SET: end of street segment [lat lon]
nPos  = 20;                             % pilot size; raise only after checks pass
rxHeight = 1.5;                         % metres, vehicle antenna, ASSUMPTION
material = "concrete";                  % ASSUMPTION: same material for all buildings
maxRefl  = 1;                           % start with one reflection

%% 2. Scene, tower and route
viewer = siteviewer("Buildings", osmFile, "Basemap", "topographic");
tx = txsite("Latitude", txLat, "Longitude", txLon, ...
    "AntennaHeight", txHeight, "TransmitterFrequency", fc);
lat = linspace(routeStart(1), routeEnd(1), nPos)';
lon = linspace(routeStart(2), routeEnd(2), nPos)';
rx = rxsite("Latitude", lat, "Longitude", lon, "AntennaHeight", rxHeight);
show(tx); show(rx);   % look at the map: tower and route must be on the street

%% 3. Ray tracing
pm = propagationModel("raytracing", "Method", "sbr", ...
    "MaxNumReflections", maxRefl, ...
    "BuildingsMaterial", material, "TerrainMaterial", material);
rays = raytrace(tx, rx, pm);
raytrace(tx, rx, pm);  % draws the rays on the map for a visual check

%% 4. Beam powers: combine paths with the array response, project on the codebook
lambda = physconst("LightSpeed") / fc;
d = lambda / 2;
n = (0:nAnt-1)';
W = exp(-1j * 2*pi * d/lambda * n * sind(beamAzDeg)) / sqrt(nAnt);   % nAnt x nBeams

P = nan(nPos, nBeams);
los = false(nPos, 1);
nPaths = zeros(nPos, 1);
geomAz = nan(nPos, 1);
for k = 1:nPos
    [az0, ~] = angle(tx, rx(k));               % geometric direction, for the LOS check
    geomAz(k) = mod(az0 - yawDeg + 180, 360) - 180;
    r = rays{k};
    if isempty(r)
        continue                                % no path: flagged by nPaths = 0
    end
    g = zeros(nBeams, 1);
    for p = 1:numel(r)
        az = mod(r(p).AngleOfDeparture(1) - yawDeg + 180, 360) - 180;
        el = r(p).AngleOfDeparture(2);
        if abs(az) > 90
            continue                            % behind the array: assume no radiation
        end
        a = exp(-1j * 2*pi * d/lambda * n * sind(az) * cosd(el));
        amp = 10^(-r(p).PathLoss / 20) * exp(-1j * r(p).PhaseShift);
        g = g + amp * (W' * a);                 % complex gain of every beam
    end
    P(k, :) = abs(g).^2;
    los(k) = any([r.LineOfSight]);
    nPaths(k) = numel(r);
end

%% 5. Quick checks before saving
[~, best] = max(P, [], 2);
fprintf("Positions with no path: %d of %d\n", sum(nPaths == 0), nPos);
fprintf("LOS positions: %d\n", sum(los));
disp(table(lat, lon, los, nPaths, geomAz, beamAzDeg(best)', ...
    'VariableNames', {'lat','lon','los','paths','geom_az','best_beam_az'}));
% For LOS positions, best_beam_az should be close to geom_az (within a few degrees).
% If not, the yaw convention or the sign in the array response is wrong.

%% 6. Save
T = array2table(P, "VariableNames", "beam" + (1:nBeams));
T = [table(lat, lon, los, nPaths, geomAz) T];
writetable(T, "kathmandu_pilot_SIMULATED.csv");
meta = struct("label", "SIMULATED, not measured", "osmFile", osmFile, "fc", fc, ...
    "nAnt", nAnt, "beamAzRange", [-60 60], "txLat", txLat, "txLon", txLon, ...
    "txHeight", txHeight, "yawDeg", yawDeg, "rxHeight", rxHeight, ...
    "material", material, "maxReflections", maxRefl, "date", string(datetime("now")), ...
    "matlabVersion", version);
fid = fopen("kathmandu_pilot_SIMULATED_meta.json", "w");
fprintf(fid, "%s", jsonencode(meta, "PrettyPrint", true));
fclose(fid);
disp("Saved kathmandu_pilot_SIMULATED.csv and _meta.json")
