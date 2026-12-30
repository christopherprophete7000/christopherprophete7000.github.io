import math

piSquared = pow(math.pi, 2)
g = 9.81
totalCost = 0

def massFerment(massFlowSugar,fermEff):
    massFlowEthanol = 0.51 * massFlowSugar * fermEff
    massFlowCO2 = 0.49 * massFlowSugar * fermEff
    massFlowSugar *= 1 - fermEff
    
    return massFlowEthanol, massFlowSugar, massFlowCO2

def massFilter(massFlowFiber, filterEff):
    massFlowFiberWaste = massFlowFiber * filterEff
    massFlowFiber *= 1 - filterEff
    
    return massFlowFiber, massFlowFiberWaste

def massDistill(massFlowEthanol, massFlowWater, massFlowSugar, massFlowFiber, massFlowFiberWaste, distillEff):
    waterOut = massFlowWater * massFlowEthanol * (1 / distillEff - 1) / (massFlowWater + massFlowFiber + massFlowSugar)
    sugarOut = massFlowSugar * massFlowEthanol * (1 / distillEff - 1) / (massFlowWater + massFlowFiber + massFlowSugar)
    fiberOut = massFlowFiber * massFlowEthanol * (1 / distillEff - 1) / (massFlowWater + massFlowFiber + massFlowSugar)
    
    massFlowFiberWaste = massFlowFiber - fiberOut
    massFlowWaterWaste = massFlowWater - waterOut
    massFlowSugarWaste = massFlowSugar - sugarOut
    
    massFlowWater = waterOut
    massFlowSugar = sugarOut
    massFlowFiber = fiberOut
    
    return massFlowWater,massFlowSugar, massFlowFiber, massFlowWaterWaste, massFlowSugarWaste, massFlowFiberWaste

def massDehydrate(massFlowWater, massFlowWaterWaste, dehyEff):
    massFlowWaterWaste = massFlowWater * dehyEff
    massFlowWater *= 1 - dehyEff
    
    return massFlowWater, massFlowWaterWaste

def pumpLoss(pumpEff, Ein): 
    return (1 - pumpEff) * Ein

def pipeFriction(density, f, diameter, volumeFlow, length):
    return density * (f * 8 * pow(volumeFlow, 3) * length / piSquared / pow(diameter, 5))

def bendValveLoss(density, volumeFlow, factor, radius):
    return density * pow(volumeFlow, 3) * factor / (2 * piSquared * pow(radius, 4))

def densityCalc(massFlowSugar, massFlowEthanol, massFlowFiber, massFlowWater):
    return ((massFlowSugar * 1599) + (massFlowEthanol * 789) + (massFlowFiber * 1311) + (massFlowWater * 997)) / (massFlowSugar + massFlowEthanol + massFlowFiber + massFlowWater)

# Inputs

volumeFlowIn = 721876 # Gallons

fermEff = .9
match fermEff:
    case .9: 
        fermCost = 320000 
        #fermEnergy = 46600
    case .75: fermCost = 380000
    case .9: fermCost = 460000
    case .95: fermCost = 1100000
filterEff = .9
match filterEff: 
    case .5: filterCost = 200000
    case .75: filterCost = 240000
    case .9: filterCost = 280000
    case .98: filterCost = 480000
distillEff = .9
match distillEff:
    case .81: distillCost = 390000
    case .9: distillCost = 460000
    case .915: distillCost = 560000
    case .98: distillCost = 1370000
dehyEff = .9
match dehyEff: 
    case .5: dehyCost = 200000
    case .75: dehyCost = 240000
    case .9: dehyCost = 280000
    case .98: dehyCost = 480000
    
#PUMP=================PUMP===============PUMP
pumpEff = .8
pumpCost = 260000
#totalCost += pumpCost


# Energies in kWh
fermEnergy = 47500
filtEnergy = 50350
distillEnergy = 47812
dehyEnergy = 50350

#PIPES=================PIPES=====================PIPES
f = 0.05
diameter = 0.11
radius = 0.5 * diameter
pipeCost = 1200 * 65 / 3.28084
print(f"Pipes: {pipeCost:.2f}")
flatCost = pipeCost

#ductwork - CO2 waste===============DUCTWORK=================DUCTWORK
ductworkDiameter = 1
ductworkCost = 228 * 10 / 3.28084
print(f"Ductwork: {ductworkCost:.2f}")
flatCost += ductworkCost
ductworkRadius = 0.5 * ductworkDiameter

#waste pipes 
wasteDiameter = 0.10
wasteCost = 1000 * 15 / 3.28084
print(f"Waste Pipes: {wasteCost:.2f}")
flatCost += wasteCost

bendFactor = 0.3
bendCost = 128 * 2
flatCost += bendCost

valveFactor = 800
valveCost = 8 * 120
flatCost += valveCost

# Unit conversions
volumeFlowIn /= 264.172 # Changes to m^3/day
volumeFlowIn /= 86400 # Changes to m^3/s
fermEnergy *= 3600 * 1000
filtEnergy *= 3600 * 1000
distillEnergy *= 3600 * 1000
dehyEnergy *= 3600 * 1000

# Initial 
fluidDensityIn = 0.20 * 1311 + 0.20 * 1599 + 0.60 * 997
massFlowIn = volumeFlowIn * fluidDensityIn
massFlowSugar = 0.20 * massFlowIn
massFlowFiber = 0.20 * massFlowIn
massFlowWater = 0.60 * massFlowIn

pipe1Length = 10 / 3.28084
pipe2Length = 10 / 3.28084 
pipe3Length = 10 / 3.28084
pipe4Length = 5 / 3.28084
pipe5Length = 30 / 3.28084

CO2Ductwork = 20 / 3.28084
distillerWasteHeight = 20 / 3.28084
dehydratorWasteHeight = 40 / 3.28084
productExitHeight = 10 / 3.28084


# Loss from first valve (input)
density = fluidDensityIn
volumeFlow = volumeFlowIn
totalCost += pumpCost * volumeFlow
fermentor = volumeFlow * fermCost
print(f"Fermentor: {fermentor:.2f}")
totalCost += fermentor
valveLossIn = bendValveLoss(density, volumeFlow, valveFactor, radius)

# Mass change from fermenter
massFlowEthanol, massFlowSugar, massFlowCO2 = massFerment(massFlowSugar, fermEff)

# Pipe loss from first pipe
density = densityCalc(massFlowSugar,massFlowEthanol, massFlowFiber, massFlowWater)
massFlow = massFlowEthanol + massFlowFiber + massFlowSugar + massFlowWater
volumeFlow = massFlow / density
filterTot = filterCost * volumeFlow
print(f"Filter: {filterTot:.2f}")
totalCost += filterTot
pipeLoss = pipeFriction(density, f, diameter, volumeFlow, pipe1Length)

# Loss from first valve (output)
valveLossOut = bendValveLoss(density, volumeFlow, valveFactor, radius)

energyLoss = valveLossIn + valveLossOut + pipeLoss

# Energy out from C02 waste
densityCO2 = 1.84
volumeFlowCO2 = massFlowCO2 / densityCO2
speed = volumeFlowCO2 / (math.pi * pow(ductworkRadius, 2))
energyCO2Out = massFlowCO2 * g * CO2Ductwork + 1/2 * massFlowCO2 * pow(speed, 2)

# Loss from second valve (input)
valveLossIn = bendValveLoss(density, volumeFlow, valveFactor, radius)

# Mass change from filter
massFlowFiber, massFlowFiberWaste = massFilter(massFlowFiber, filterEff)

# Pipe loss from second pipe
density = densityCalc(massFlowSugar,massFlowEthanol, massFlowFiber, massFlowWater)
massFlow = massFlowEthanol + massFlowFiber + massFlowSugar + massFlowWater
volumeFlow = massFlow / density
distiller = volumeFlow * distillCost
print(f"Distiller {distiller:.2f}")
totalCost += distiller
pipeLoss = pipeFriction(density, f, diameter, volumeFlow, pipe2Length)

# Loss from second valve (output)
valveLossOut = bendValveLoss(density, volumeFlow, valveFactor, radius)

energyLoss += valveLossIn + valveLossOut + pipeLoss

# Energy out from filter waste
densityFilterOut = densityCalc(0, 0, massFlowFiberWaste, 0)
volumeFlowFilterOut = massFlowFiberWaste / densityFilterOut
speed = volumeFlowFilterOut / (math.pi * pow(radius, 2))
energyFilterOut = 1/2 * massFlowFiberWaste * pow(speed, 2)

# Loss from third valve (input)
valveLossIn = bendValveLoss(density, volumeFlow, valveFactor, radius)

# Mass change from distiller
massFlowWater, massFlowSugar, massFlowFiber, massFlowWaterWaste, massFlowSugarWaste, massFlowFiberWaste = massDistill(massFlowEthanol, massFlowWater, massFlowSugar, massFlowFiber, massFlowFiberWaste, distillEff)

# Pipe loss from third pipe
density = densityCalc(massFlowSugar,massFlowEthanol, massFlowFiber, massFlowWater)
massFlow = massFlowEthanol + massFlowFiber + massFlowSugar + massFlowWater
volumeFlow = massFlow / density
dehydrator = volumeFlow * dehyCost
print(f"dehydrator: {dehydrator:.2f}")
totalCost += dehydrator
pipeLoss = pipeFriction(density, f, diameter, volumeFlow, pipe3Length)

# Loss from third valve (output)
valveLossOut = bendValveLoss(density, volumeFlow, valveFactor, radius)

energyLoss += valveLossIn + valveLossOut + pipeLoss

# Energy out from distiller waste
densityDistillerOut = densityCalc(massFlowSugarWaste, 0, massFlowFiberWaste, massFlowWaterWaste)
massFlowDistillerWaste = massFlowSugarWaste + massFlowFiberWaste + massFlowWaterWaste
volumeFlowDistillerOut = massFlowDistillerWaste / densityDistillerOut
speed = volumeFlowDistillerOut / (math.pi * pow(radius, 2))
energyDistillerOut = massFlowDistillerWaste * g * distillerWasteHeight + 1/2 * massFlowDistillerWaste * pow(speed, 2)

# Loss from fourth valve (input)
valveLossIn = bendValveLoss(density, volumeFlow, valveFactor, radius)

# Mass change from dehydrator
massFlowWater, massFlowWaterWaste = massDehydrate(massFlowWater, massFlowWaterWaste, dehyEff)

# Final pipe and bend loss
density = densityCalc(massFlowSugar,massFlowEthanol, massFlowFiber, massFlowWater)
massFlow = massFlowEthanol + massFlowFiber + massFlowSugar + massFlowWater
volumeFlow = massFlow / density
pipe4Loss = pipeFriction(density, f, diameter, volumeFlow, pipe4Length)
bend1Loss = bendValveLoss(density, volumeFlow, bendFactor, radius)
pipe5Loss = pipeFriction(density, f, diameter, volumeFlow, pipe5Length)
bend2Loss = bendValveLoss(density, volumeFlow, bendFactor, radius)

# Loss from fourth valve (output)
valveLossOut = bendValveLoss(density, volumeFlow, valveFactor, radius)

energyLoss += valveLossIn + valveLossOut + pipe4Loss + bend1Loss + pipe5Loss + bend2Loss

# Energy out from dehydrator waste
densityDehydratorOut = densityCalc(0, 0, 0, massFlowWaterWaste)
volumeFlowDehydratorOut = massFlowWaterWaste / densityDehydratorOut
speed = volumeFlowDehydratorOut / (math.pi * pow(radius, 2))
energyDehydratorOut = massFlowWaterWaste * g * dehydratorWasteHeight + 1/2 * massFlowWaterWaste * pow(speed, 2)

# Energy out from final product
speed = volumeFlow / (math.pi * pow(radius, 2))
energyProductOut = massFlow * g * productExitHeight + 1/2 * massFlow * pow(speed, 2)

# Final calculations
Eout = energyCO2Out + energyFilterOut + energyDistillerOut + energyDehydratorOut + energyProductOut
Ein  = (energyLoss + Eout) / pumpEff

ethanolPercent = massFlowEthanol / massFlow

Ein *= 86400 # Converts to J/day
volumeFlowOut = volumeFlow * 264.172 * 86400 # Converts to gal/day
ethanolEnergy = volumeFlowOut * ethanolPercent * 80100000 # Converts to J/day

energyROI = ethanolEnergy / (Ein + fermEnergy + filtEnergy + distillEnergy + dehyEnergy)

requiredInput = volumeFlowIn * 86400 * 264.172 * (100000 / volumeFlowOut)

finalCost = totalCost + flatCost + 1760000 + 12000

# Outputs
print()
print(f"Machine cost: {totalCost:.2f}; Flat cost: {flatCost:.2f}; FINAL COST: {finalCost:.2f}")
print(f'Ethanol purity: {ethanolPercent * 100 :.1f}%')
print(f'Volume out: {volumeFlowOut:.0f} gal')
print(f'Energy ROI: {energyROI:.2f}')
print(f'Required input for 100,000 gal of product: {requiredInput:.0f}')