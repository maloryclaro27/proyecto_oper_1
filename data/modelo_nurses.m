%% Modelo de programación entera 0-1 para turnos de enfermeras
% Basado en:
% Ebru Yilmaz, "A Mathematical Programming Model for Scheduling of Nurses' Labor Shifts"
% J Med Syst (2012) 36:491–496

clear; clc;

%% Parámetros del problema

% Número total de enfermeras
TN = 100;              % Total Nurses (artículo: 10)

% Horizonte de planificación
D = 7;                % días
S = 3;                % turnos por día
T = D * S;            % número total de turnos (21)

%Se cumplen con mas de 2000 variables porque el hacer enfermeras (100) *
%turnos (21) alcanzamos 2100 variables

% Duración de cada turno (horas)
h = 8;                % 8 horas por turno

% Máximo de horas de trabajo por semana para cada enfermera
WH = 40;              % artículo: 40 horas

% Parámetros de demanda mínima y máxima por turno (N_min y N_max)
% Tomados de las Tablas 1 y 2 del artículo (formato aplanado j = 1..21)
% Estructura: [día1_turno1, día1_turno2, día1_turno3, día2_turno1, ..., día7_turno3]

% Mínimo de enfermeras por turno N_j(min)
Nmin_matrix = [ ...
    3 3 4 4 3 1 1;  % fila 1 (primer turno de cada día)
    2 3 2 2 2 1 1;  % fila 2 (segundo turno de cada día)
    1 1 1 1 1 1 1]; % fila 3 (tercer turno de cada día)

% Máximo de enfermeras por turno N_j(max)
Nmax_matrix = [ ...
    5 4 5 5 4 2 1;  % fila 1
    3 4 3 3 4 1 1;  % fila 2
    2 2 2 2 2 1 1]; % fila 3

% Aplanar matrices por columnas (día1_turno1, día1_turno2, día1_turno3, día2_..., etc.)
Nmin = reshape(Nmin_matrix, 1, []);   % 1 x 21
Nmax = reshape(Nmax_matrix, 1, []);   % 1 x 21

%% Variables de decisión
% x_ij = 1 si la enfermera i trabaja el turno j, 0 en otro caso
% Vamos a vectorizar x en un vector columna:
% índice lineal k = (i-1)*T + j, con i = 1..TN, j = 1..T
nvars = TN * T;

% Índices de variables enteras binarias
intcon = 1:nvars;

% Cotas inferiores y superiores (binario)
lb = zeros(nvars,1);
ub = ones(nvars,1);

%% Función objetivo
% Del artículo: se minimiza el tiempo ocioso total:
% Idle = TN*WH - h * sum_{i,j} x_ij
% Como TN*WH es constante, es equivalente a maximizar sum x_ij.
% intlinprog sólo minimiza, así que usamos:
% Min f^T x, con f = -h para cada variable -> Min(-h * sum x_ij) = Max(sum x_ij)

f = -h * ones(nvars,1);

%% Construcción de restricciones A * x <= b

% 1) Restricciones de límite de horas por enfermera:
%    h * sum_{j} x_ij <= WH,  para cada i = 1..TN

A_hours = zeros(TN, nvars);
b_hours = WH * ones(TN,1);

for i = 1:TN
    for j = 1:T
        k = (i-1)*T + j;      % índice de x_ij en el vector x
        A_hours(i, k) = h;    % coeficiente h en la restricción de la enfermera i
    end
end

% 2) Restricciones de descanso:
%    Para cada enfermera i y cada bloque de 3 turnos consecutivos:
%    x_ij + x_i(j+1) + x_i(j+2) <= 1,  j = 1..T-2

num_rest_rows = TN * (T - 2);
A_rest = zeros(num_rest_rows, nvars);
b_rest = ones(num_rest_rows, 1);

row = 1;
for i = 1:TN
    for j = 1:(T-2)
        k1 = (i-1)*T + j;
        k2 = (i-1)*T + (j+1);
        k3 = (i-1)*T + (j+2);
        A_rest(row, [k1 k2 k3]) = 1;
        row = row + 1;
    end
end

% 3) Restricciones de mínimo y máximo de enfermeras por turno:
%    Nmin(j) <= sum_i x_ij <= Nmax(j)
%    Esto se implementa como:
%    sum_i x_ij <= Nmax(j)
%   -sum_i x_ij <= -Nmin(j)

A_max = zeros(T, nvars);
b_max = zeros(T, 1);

A_min = zeros(T, nvars);
b_min = zeros(T, 1);

for j = 1:T
    % sum_i x_ij
    for i = 1:TN
        k = (i-1)*T + j;
        A_max(j, k) = 1;    % sum_i x_ij <= Nmax(j)
        A_min(j, k) = -1;   % -sum_i x_ij <= -Nmin(j)
    end
    
    b_max(j) = Nmax(j);
    b_min(j) = -Nmin(j);
end

% Unimos todas las restricciones de tipo <=
A = [A_hours;
     A_rest;
     A_max;
     A_min];

b = [b_hours;
     b_rest;
     b_max;
     b_min];

%% No hay restricciones de igualdad en este modelo
Aeq = [];
beq = [];

%% Resolver el modelo con intlinprog

options = optimoptions('intlinprog', ...
    'Display', 'iter', ...        % 'off' si no quieres salida
    'Heuristics', 'advanced', ...
    'CutGeneration', 'advanced');

[x_opt, fval, exitflag, output] = intlinprog(f, intcon, A, b, Aeq, beq, lb, ub, options);

%% Procesar y mostrar solución

if exitflag <= 0
    disp('No se encontró solución óptima (revisa exitflag y output).');
else
    % Reconstruir matriz X de tamaño TN x T
    X = reshape(round(x_opt), T, TN)';   % filas: enfermeras, columnas: turnos
    
    fprintf('\nValor de la función objetivo (Min -h * sum x_ij): %g\n', fval);
    total_shifts = sum(X, 'all');
    fprintf('Número total de turnos asignados: %d\n', total_shifts);
    
    % Horas trabajadas por cada enfermera
    hours_per_nurse = h * sum(X, 2);
    disp('Horas trabajadas por cada enfermera:');
    disp(hours_per_nurse);
    
    % Mostrar tabla enfermeras x turnos (1 = trabaja, 0 = no)
    disp('Matriz de asignación X (filas = enfermeras, columnas = turnos 1..21):');
    disp(X);

    % Guardar resultado en Excel - VERSIÓN CORREGIDA
    filename = 'asignacion_turnos.xlsx';

    % Crear headers como cell array en lugar de string array
    headers = {'Enfermera'};
    for j = 1:T
        headers{end+1} = sprintf('Turno %d', j);
    end
    
    num_enfermeras = TN;
    fila_ids = (1:num_enfermeras)';
    
    % Crear tabla como cell array
    tabla = num2cell([fila_ids, X]);
    
    % Combinar headers y datos
    excel_data = [headers; tabla];
    
    % Escribir usando writematrix o writecell con cell array
    writecell(excel_data, filename, 'Sheet', 'Asignacion');
    
    % Alternativa: escribir por separado (también funciona)
    % writecell(headers, filename, 'Sheet', 'Asignacion', 'Range', 'A1');
    % writecell(tabla, filename, 'Sheet', 'Asignacion', 'Range', 'A2');
    
    disp('Archivo Excel "asignacion_turnos.xlsx" generado correctamente.');

    % Información adicional sobre la asignación
    fprintf('\n--- RESUMEN DE ASIGNACIÓN ---\n');
    fprintf('Total de enfermeras: %d\n', TN);
    fprintf('Total de turnos en la semana: %d\n', T);
    fprintf('Total de asignaciones realizadas: %d\n', total_shifts);
    fprintf('Horas totales trabajadas: %d\n', total_shifts * h);
    fprintf('Promedio de turnos por enfermera: %.2f\n', total_shifts / TN);
    fprintf('Promedio de horas por enfermera: %.2f\n', mean(hours_per_nurse));
    
    % Verificar cumplimiento de restricciones
    fprintf('\n--- VERIFICACIÓN DE RESTRICCIONES ---\n');
    
    % Verificar límites por turno
    for j = 1:T
        enfermeras_en_turno = sum(X(:, j));
        if enfermeras_en_turno < Nmin(j)
            fprintf('ADVERTENCIA: Turno %d tiene %d enfermeras (mínimo requerido: %d)\n', j, enfermeras_en_turno, Nmin(j));
        elseif enfermeras_en_turno > Nmax(j)
            fprintf('ADVERTENCIA: Turno %d tiene %d enfermeras (máximo permitido: %d)\n', j, enfermeras_en_turno, Nmax(j));
        end
    end
    
    % Verificar límites de horas
    enfermeras_sobrecargadas = sum(hours_per_nurse > WH);
    if enfermeras_sobrecargadas > 0
        fprintf('ADVERTENCIA: %d enfermeras exceden el límite de %d horas\n', enfermeras_sobrecargadas, WH);
    end
    
    fprintf('Verificación completada.\n');
end