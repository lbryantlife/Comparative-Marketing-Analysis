'use client'

import { useState, useCallback, useEffect } from 'react'
import Link from 'next/link'

interface PropertyData {
  label: string
  mls_number: string
  address: string
  city: string
  state: string
  zip_code: string
  list_price: string
  sale_price: string
  sqft: string
  bedrooms: string
  bathrooms: string
  year_built: string
  dom: string
  price_per_sqft: string
  lot_size: string
  garage: string
  pool: string
  notes: string
  // New fields from CMA template
  stories: string
  dining_areas: string
  living_other_rms: string
  exterior: string
  updated: string
  heating_ac: string
  roof: string
  kitchen_equip: string
  fireplace_fence: string
  extra_features: string
  flooring: string
  trees_lot_extras: string
  sprinkler: string
  location_rating: string
  utility_rm: string
  seller_paid_closing_costs: string
  sale_date: string
  adjusted_price: string
  adjustment_amount: string
}

interface CMAFormData {
  agent_name: string
  agent_license: string
  client_name: string
  title: string
  subject: PropertyData
  comparables: PropertyData[]
}

// PropertySection component moved outside to prevent recreation on each render
function PropertySection({
  property,
  index,
  title,
  onUpdate,
}: {
  property: PropertyData
  index: number | 'subject'
  title: string
  onUpdate: (index: number | 'subject', field: keyof PropertyData, value: string) => void
}) {
  return (
    <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
      <h3 className="text-xl font-semibold mb-4 text-blue-400">{title}</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">MLS Number</label>
          <input
            type="text"
            value={property.mls_number}
            onChange={(e) => onUpdate(index, 'mls_number', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Address</label>
          <input
            type="text"
            value={property.address}
            onChange={(e) => onUpdate(index, 'address', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">City</label>
          <input
            type="text"
            value={property.city}
            onChange={(e) => onUpdate(index, 'city', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">State</label>
          <input
            type="text"
            value={property.state}
            onChange={(e) => onUpdate(index, 'state', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Zip Code</label>
          <input
            type="text"
            value={property.zip_code}
            onChange={(e) => onUpdate(index, 'zip_code', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">List Price ($)</label>
          <input
            type="number"
            value={property.list_price}
            onChange={(e) => onUpdate(index, 'list_price', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Sale Price ($)</label>
          <input
            type="number"
            value={property.sale_price}
            onChange={(e) => onUpdate(index, 'sale_price', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Square Feet</label>
          <input
            type="number"
            value={property.sqft}
            onChange={(e) => onUpdate(index, 'sqft', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Price per Sq Ft ($)</label>
          <input
            type="text"
            value={property.price_per_sqft}
            readOnly
            className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-gray-300"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Bedrooms</label>
          <input
            type="number"
            value={property.bedrooms}
            onChange={(e) => onUpdate(index, 'bedrooms', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Bathrooms</label>
          <input
            type="number"
            step="0.1"
            value={property.bathrooms}
            onChange={(e) => onUpdate(index, 'bathrooms', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Year Built</label>
          <input
            type="number"
            value={property.year_built}
            onChange={(e) => onUpdate(index, 'year_built', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Days on Market (DOM)</label>
          <input
            type="number"
            value={property.dom}
            onChange={(e) => onUpdate(index, 'dom', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Lot Size</label>
          <input
            type="text"
            value={property.lot_size}
            onChange={(e) => onUpdate(index, 'lot_size', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Garage</label>
          <input
            type="text"
            value={property.garage}
            onChange={(e) => onUpdate(index, 'garage', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Pool</label>
          <input
            type="text"
            value={property.pool}
            onChange={(e) => onUpdate(index, 'pool', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        {/* Structure Fields */}
        <div className="md:col-span-2 lg:col-span-3 mt-4 pt-4 border-t border-gray-700">
          <h4 className="text-lg font-semibold text-gray-300 mb-3">Structure & Features</h4>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1"># Stories</label>
          <input
            type="number"
            value={property.stories}
            onChange={(e) => onUpdate(index, 'stories', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Dining Areas</label>
          <input
            type="text"
            value={property.dining_areas}
            onChange={(e) => onUpdate(index, 'dining_areas', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Living/Other Rms</label>
          <input
            type="text"
            value={property.living_other_rms}
            onChange={(e) => onUpdate(index, 'living_other_rms', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Exterior</label>
          <input
            type="text"
            value={property.exterior}
            onChange={(e) => onUpdate(index, 'exterior', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Updated?</label>
          <select
            value={property.updated}
            onChange={(e) => onUpdate(index, 'updated', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Select...</option>
            <option value="Yes">Yes</option>
            <option value="No">No</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Heating/AC</label>
          <input
            type="text"
            value={property.heating_ac}
            onChange={(e) => onUpdate(index, 'heating_ac', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Roof</label>
          <input
            type="text"
            value={property.roof}
            onChange={(e) => onUpdate(index, 'roof', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Kitchen Equip</label>
          <input
            type="text"
            value={property.kitchen_equip}
            onChange={(e) => onUpdate(index, 'kitchen_equip', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Fireplace/Fence</label>
          <input
            type="text"
            value={property.fireplace_fence}
            onChange={(e) => onUpdate(index, 'fireplace_fence', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Extra Features</label>
          <input
            type="text"
            value={property.extra_features}
            onChange={(e) => onUpdate(index, 'extra_features', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Flooring</label>
          <input
            type="text"
            value={property.flooring}
            onChange={(e) => onUpdate(index, 'flooring', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Trees/Lot Extras</label>
          <input
            type="text"
            value={property.trees_lot_extras}
            onChange={(e) => onUpdate(index, 'trees_lot_extras', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Sprinkler?</label>
          <select
            value={property.sprinkler}
            onChange={(e) => onUpdate(index, 'sprinkler', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Select...</option>
            <option value="Yes">Yes</option>
            <option value="No">No</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Location Rating</label>
          <select
            value={property.location_rating}
            onChange={(e) => onUpdate(index, 'location_rating', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Select...</option>
            <option value="Superior">Superior</option>
            <option value="Inferior">Inferior</option>
            <option value="Equal">Equal</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Utility Rm.</label>
          <input
            type="text"
            value={property.utility_rm}
            onChange={(e) => onUpdate(index, 'utility_rm', e.target.value)}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        
        {/* Financial Fields - Only for Comparables */}
        {index !== 'subject' && (
          <>
            <div className="md:col-span-2 lg:col-span-3 mt-4 pt-4 border-t border-gray-700">
              <h4 className="text-lg font-semibold text-gray-300 mb-3">Financial & Sale Info</h4>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Date of Sale</label>
              <input
                type="date"
                value={property.sale_date}
                onChange={(e) => onUpdate(index, 'sale_date', e.target.value)}
                className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Seller Paid Closing Costs ($)</label>
              <input
                type="number"
                value={property.seller_paid_closing_costs}
                onChange={(e) => onUpdate(index, 'seller_paid_closing_costs', e.target.value)}
                className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Adjustment Amount ($)</label>
              <input
                type="text"
                value={property.adjustment_amount}
                readOnly
                className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-gray-300"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Adjusted Price ($)</label>
              <input
                type="text"
                value={property.adjusted_price}
                readOnly
                className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded-md text-gray-300"
              />
            </div>
          </>
        )}
        
        <div className="md:col-span-2 lg:col-span-3">
          <label className="block text-sm font-medium mb-1">Notes</label>
          <textarea
            value={property.notes}
            onChange={(e) => onUpdate(index, 'notes', e.target.value)}
            rows={2}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>
    </div>
  )
}

export default function CMAForm() {
  const [formData, setFormData] = useState<CMAFormData>({
    agent_name: '',
    agent_license: '',
    client_name: '',
    title: '',
    subject: {
      label: 'Subject',
      mls_number: '',
      address: '',
      city: '',
      state: 'TX',
      zip_code: '',
      list_price: '',
      sale_price: '',
      sqft: '',
      bedrooms: '',
      bathrooms: '',
      year_built: '',
      dom: '',
      price_per_sqft: '',
      lot_size: '',
      garage: '',
      pool: '',
      notes: '',
      stories: '',
      dining_areas: '',
      living_other_rms: '',
      exterior: '',
      updated: '',
      heating_ac: '',
      roof: '',
      kitchen_equip: '',
      fireplace_fence: '',
      extra_features: '',
      flooring: '',
      trees_lot_extras: '',
      sprinkler: '',
      location_rating: '',
      utility_rm: '',
      seller_paid_closing_costs: '',
      sale_date: '',
      adjusted_price: '',
      adjustment_amount: '',
    },
    comparables: [
      {
        label: 'Sale #1',
        mls_number: '',
        address: '',
        city: '',
        state: 'TX',
        zip_code: '',
        list_price: '',
        sale_price: '',
        sqft: '',
        bedrooms: '',
        bathrooms: '',
        year_built: '',
        dom: '',
        price_per_sqft: '',
        lot_size: '',
        garage: '',
        pool: '',
        notes: '',
        stories: '',
        dining_areas: '',
        living_other_rms: '',
        exterior: '',
        updated: '',
        heating_ac: '',
        roof: '',
        kitchen_equip: '',
        fireplace_fence: '',
        extra_features: '',
        flooring: '',
        trees_lot_extras: '',
        sprinkler: '',
        location_rating: '',
        utility_rm: '',
        seller_paid_closing_costs: '',
        sale_date: '',
        adjusted_price: '',
        adjustment_amount: '',
      },
      {
        label: 'Sale #2',
        mls_number: '',
        address: '',
        city: '',
        state: 'TX',
        zip_code: '',
        list_price: '',
        sale_price: '',
        sqft: '',
        bedrooms: '',
        bathrooms: '',
        year_built: '',
        dom: '',
        price_per_sqft: '',
        lot_size: '',
        garage: '',
        pool: '',
        notes: '',
        stories: '',
        dining_areas: '',
        living_other_rms: '',
        exterior: '',
        updated: '',
        heating_ac: '',
        roof: '',
        kitchen_equip: '',
        fireplace_fence: '',
        extra_features: '',
        flooring: '',
        trees_lot_extras: '',
        sprinkler: '',
        location_rating: '',
        utility_rm: '',
        seller_paid_closing_costs: '',
        sale_date: '',
        adjusted_price: '',
        adjustment_amount: '',
      },
      {
        label: 'Sale #3',
        mls_number: '',
        address: '',
        city: '',
        state: 'TX',
        zip_code: '',
        list_price: '',
        sale_price: '',
        sqft: '',
        bedrooms: '',
        bathrooms: '',
        year_built: '',
        dom: '',
        price_per_sqft: '',
        lot_size: '',
        garage: '',
        pool: '',
        notes: '',
        stories: '',
        dining_areas: '',
        living_other_rms: '',
        exterior: '',
        updated: '',
        heating_ac: '',
        roof: '',
        kitchen_equip: '',
        fireplace_fence: '',
        extra_features: '',
        flooring: '',
        trees_lot_extras: '',
        sprinkler: '',
        location_rating: '',
        utility_rm: '',
        seller_paid_closing_costs: '',
        sale_date: '',
        adjusted_price: '',
        adjustment_amount: '',
      },
    ],
  })

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const [savedCmaId, setSavedCmaId] = useState<string | null>(null)

  const updateProperty = useCallback((index: number | 'subject', field: keyof PropertyData, value: string) => {
    setFormData((prev) => {
      if (index === 'subject') {
        return {
          ...prev,
          subject: { ...prev.subject, [field]: value },
        }
      } else {
        const comparables = [...prev.comparables]
        comparables[index] = { ...comparables[index], [field]: value }
        return { ...prev, comparables }
      }
    })
  }, [])

  // Auto-calculate price per sqft when price or sqft changes
  useEffect(() => {
    const calculateForProperty = (property: PropertyData, index: number | 'subject') => {
      const salePrice = parseFloat(property.sale_price) || parseFloat(property.list_price) || 0
      const sqft = parseFloat(property.sqft) || 0
      if (sqft > 0 && salePrice > 0) {
        const pricePerSqft = (salePrice / sqft).toFixed(2)
        setFormData((prev) => {
          if (index === 'subject') {
            if (prev.subject.price_per_sqft !== pricePerSqft) {
              return {
                ...prev,
                subject: { ...prev.subject, price_per_sqft: pricePerSqft },
              }
            }
          } else {
            const comparables = [...prev.comparables]
            if (comparables[index].price_per_sqft !== pricePerSqft) {
              comparables[index] = { ...comparables[index], price_per_sqft: pricePerSqft }
              return { ...prev, comparables }
            }
          }
          return prev
        })
      }
    }

    calculateForProperty(formData.subject, 'subject')
    formData.comparables.forEach((comp, idx) => {
      calculateForProperty(comp, idx)
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [
    formData.subject.sale_price,
    formData.subject.list_price,
    formData.subject.sqft,
    formData.comparables[0]?.sale_price,
    formData.comparables[0]?.list_price,
    formData.comparables[0]?.sqft,
    formData.comparables[1]?.sale_price,
    formData.comparables[1]?.list_price,
    formData.comparables[1]?.sqft,
    formData.comparables[2]?.sale_price,
    formData.comparables[2]?.list_price,
    formData.comparables[2]?.sqft,
  ])

  // Calculate all adjustments and adjusted prices for comparables
  useEffect(() => {
    // Adjustment configuration (matches backend)
    const getPriceRange = (salePrice: number): string => {
      if (salePrice < 300000) return 'under_300k'
      if (salePrice < 600000) return '300k_599k'
      if (salePrice < 1000000) return '600k_999k'
      return '1m_plus'
    }

    const ADJUSTMENT_CONFIG = {
      bathroom: {
        under_300k: { full: 5500, half: 3000 },
        '300k_599k': { full: 6000, half: 3000 },
        '600k_999k': { full: 8000, half: 5000 },
        '1m_plus': { full: 12000, half: 6250 }
      },
      deck: { amount: 800 },
      roof: { per_year: -1000, max_adjustment: -10000 },
      kitchen_equip: { ss_premium: -5000 },
      fireplace: { amount: 1500 },
      sprinkler: { amount: 3000 },
      garage: {
        under_300k: 5000,
        '300k_599k': 8000,
        '600k_999k': 10000,
        '1m_plus': 14000
      },
      pool: {
        under_300k: 20000,
        '300k_599k': 20000,
        '600k_999k': 25000,
        '1m_plus': 31000
      }
    }

    // Helper functions
    const calculateSqftAdjustment = (subjectSqft: number, compSqft: number, compPricePerSqft: number): number => {
      const sqftDiff = subjectSqft - compSqft
      if (Math.abs(sqftDiff) <= 100) return 0
      const excess = Math.abs(sqftDiff) - 100
      const adjPerSqft = compPricePerSqft * 0.5
      return sqftDiff > 0 ? excess * adjPerSqft : -excess * adjPerSqft
    }

    const calculateBathroomAdjustment = (subjectBaths: number, compBaths: number, priceRange: string): number => {
      if (!subjectBaths || !compBaths) return 0
      const subjectFull = Math.floor(subjectBaths)
      const subjectHalf = (subjectBaths - subjectFull) >= 0.5 ? 1 : 0
      const compFull = Math.floor(compBaths)
      const compHalf = (compBaths - compFull) >= 0.5 ? 1 : 0
      const fullDiff = subjectFull - compFull
      const halfDiff = subjectHalf - compHalf
      const config = ADJUSTMENT_CONFIG.bathroom[priceRange as keyof typeof ADJUSTMENT_CONFIG.bathroom] || ADJUSTMENT_CONFIG.bathroom['300k_599k']
      return (fullDiff * config.full) + (halfDiff * config.half)
    }

    const extractYear = (roofStr: string): number | null => {
      const match = roofStr.match(/\b(19|20)\d{2}\b/)
      return match ? parseInt(match[0]) : null
    }

    const calculateRoofAdjustment = (subjectRoof: string, compRoof: string): number => {
      if (!subjectRoof || !compRoof) return 0
      const subjectYear = extractYear(subjectRoof)
      const compYear = extractYear(compRoof)
      if (!subjectYear || !compYear) return 0
      const yearDiff = compYear - subjectYear
      let adjustment = yearDiff * ADJUSTMENT_CONFIG.roof.per_year
      if (adjustment < ADJUSTMENT_CONFIG.roof.max_adjustment) {
        adjustment = ADJUSTMENT_CONFIG.roof.max_adjustment
      }
      return adjustment
    }

    const calculateKitchenAdjustment = (subjectKitchen: string, compKitchen: string): number => {
      if (!subjectKitchen || !compKitchen) return 0
      const subjectHasSS = subjectKitchen.toLowerCase().includes('ss')
      const compHasSS = compKitchen.toLowerCase().includes('ss')
      if (compHasSS && !subjectHasSS) return ADJUSTMENT_CONFIG.kitchen_equip.ss_premium
      if (subjectHasSS && !compHasSS) return -ADJUSTMENT_CONFIG.kitchen_equip.ss_premium
      return 0
    }

    const hasFeature = (value: string): boolean => {
      const val = value.toLowerCase().trim()
      return ['y', 'yes', '1', 'true'].includes(val)
    }

    const calculateDeckAdjustment = (subjectDeck: string, compDeck: string): number => {
      if (!subjectDeck || !compDeck) return 0
      const subjectHas = hasFeature(subjectDeck)
      const compHas = hasFeature(compDeck)
      if (subjectHas && !compHas) return ADJUSTMENT_CONFIG.deck.amount
      if (compHas && !subjectHas) return -ADJUSTMENT_CONFIG.deck.amount
      return 0
    }

    const extractGarageCount = (garageStr: string): number => {
      const match = garageStr.match(/\b(\d+)\b/)
      return match ? parseInt(match[1]) : 0
    }

    const calculateGarageAdjustment = (subjectGarage: string, compGarage: string, priceRange: string): number => {
      if (!subjectGarage || !compGarage) return 0
      const subjectBays = extractGarageCount(subjectGarage)
      const compBays = extractGarageCount(compGarage)
      if (subjectBays === 0 || compBays === 0) return 0
      const bayDiff = subjectBays - compBays
      const perBayRate = ADJUSTMENT_CONFIG.garage[priceRange as keyof typeof ADJUSTMENT_CONFIG.garage] || ADJUSTMENT_CONFIG.garage['300k_599k']
      return bayDiff * perBayRate
    }

    const calculatePoolAdjustment = (subjectPool: string, compPool: string, priceRange: string): number => {
      if (!subjectPool || !compPool) return 0
      const subjectHas = hasFeature(subjectPool) || subjectPool.toLowerCase().includes('pool')
      const compHas = hasFeature(compPool) || compPool.toLowerCase().includes('pool')
      const poolAmount = ADJUSTMENT_CONFIG.pool[priceRange as keyof typeof ADJUSTMENT_CONFIG.pool] || ADJUSTMENT_CONFIG.pool['300k_599k']
      if (subjectHas && !compHas) return poolAmount
      if (compHas && !subjectHas) return -poolAmount
      return 0
    }

    const extractFireplaceCount = (value: string): number => {
      const match = value.toLowerCase().match(/(\d+)\s*(?:fireplace|fp)/)
      if (match) return parseInt(match[1])
      const numMatch = value.match(/^\s*(\d+)\s*$/)
      if (numMatch) return parseInt(numMatch[1])
      if (value.includes('1') || value.toLowerCase().includes('one')) return 1
      return 0
    }

    const calculateFireplaceAdjustment = (subjectFireplace: string, compFireplace: string): number => {
      if (!subjectFireplace || !compFireplace) return 0
      const subjectCount = extractFireplaceCount(subjectFireplace)
      const compCount = extractFireplaceCount(compFireplace)
      if (subjectCount === 0 && compCount === 0) return 0
      const fireplaceDiff = subjectCount - compCount
      return fireplaceDiff * ADJUSTMENT_CONFIG.fireplace.amount
    }

    const calculateSprinklerAdjustment = (subjectSprinkler: string, compSprinkler: string): number => {
      if (!subjectSprinkler || !compSprinkler) return 0
      const subjectHas = hasFeature(subjectSprinkler)
      const compHas = hasFeature(compSprinkler)
      if (subjectHas && !compHas) return ADJUSTMENT_CONFIG.sprinkler.amount
      if (compHas && !subjectHas) return -ADJUSTMENT_CONFIG.sprinkler.amount
      return 0
    }

    // Calculate all adjustments for a comparable
    const calculateAllAdjustments = (subject: PropertyData, comp: PropertyData): { total: number; breakdown: Record<string, number> } => {
      const compSalePrice = parseFloat(comp.sale_price) || parseFloat(comp.list_price) || 0
      if (compSalePrice === 0) return { total: 0, breakdown: {} }

      const priceRange = getPriceRange(compSalePrice)
      const breakdown: Record<string, number> = {}

      // Square footage
      const subjectSqft = parseFloat(subject.sqft) || 0
      const compSqft = parseFloat(comp.sqft) || 0
      const compPricePerSqft = parseFloat(comp.price_per_sqft) || (compSqft > 0 ? compSalePrice / compSqft : 0)
      if (subjectSqft > 0 && compSqft > 0 && compPricePerSqft > 0) {
        breakdown.sqft = calculateSqftAdjustment(subjectSqft, compSqft, compPricePerSqft)
      } else {
        breakdown.sqft = 0
      }

      // Bathrooms
      const subjectBaths = parseFloat(subject.bathrooms) || 0
      const compBaths = parseFloat(comp.bathrooms) || 0
      breakdown.bathrooms = calculateBathroomAdjustment(subjectBaths, compBaths, priceRange)

      // Roof
      breakdown.roof = calculateRoofAdjustment(subject.roof || '', comp.roof || '')

      // Kitchen
      breakdown.kitchen_equip = calculateKitchenAdjustment(subject.kitchen_equip || '', comp.kitchen_equip || '')

      // Deck - check extra_features for "deck"
      const subjectDeck = subject.extra_features?.toLowerCase().includes('deck') ? 'Y' : ''
      const compDeck = comp.extra_features?.toLowerCase().includes('deck') ? 'Y' : ''
      breakdown.deck = calculateDeckAdjustment(subjectDeck || '', compDeck || '')

      // Garage
      breakdown.garage = calculateGarageAdjustment(subject.garage || '', comp.garage || '', priceRange)

      // Pool
      breakdown.pool = calculatePoolAdjustment(subject.pool || '', comp.pool || '', priceRange)

      // Fireplace
      breakdown.fireplace = calculateFireplaceAdjustment(subject.fireplace_fence || '', comp.fireplace_fence || '')

      // Sprinkler
      breakdown.sprinkler = calculateSprinklerAdjustment(subject.sprinkler || '', comp.sprinkler || '')

      // Calculate total
      const total = Object.values(breakdown).reduce((sum, val) => sum + val, 0)

      return { total, breakdown }
    }

    setFormData((prev) => {
      const comparables = prev.comparables.map((comp) => {
        const compSalePrice = parseFloat(comp.sale_price) || parseFloat(comp.list_price) || 0

        if (compSalePrice === 0) {
          return {
            ...comp,
            adjustment_amount: '',
            adjusted_price: '',
          }
        }

        // Calculate all adjustments
        const { total, breakdown } = calculateAllAdjustments(prev.subject, comp)
        const adjustedPrice = compSalePrice + total

        return {
          ...comp,
          adjustment_amount: total.toFixed(2),
          adjusted_price: adjustedPrice.toFixed(2),
        }
      })

      return { ...prev, comparables }
    })
  }, [
    formData.subject.sqft,
    formData.subject.bathrooms,
    formData.subject.roof,
    formData.subject.kitchen_equip,
    formData.subject.extra_features,
    formData.subject.garage,
    formData.subject.pool,
    formData.subject.fireplace_fence,
    formData.subject.sprinkler,
    formData.comparables[0]?.sqft,
    formData.comparables[0]?.sale_price,
    formData.comparables[0]?.list_price,
    formData.comparables[0]?.price_per_sqft,
    formData.comparables[0]?.bathrooms,
    formData.comparables[0]?.roof,
    formData.comparables[0]?.kitchen_equip,
    formData.comparables[0]?.extra_features,
    formData.comparables[0]?.garage,
    formData.comparables[0]?.pool,
    formData.comparables[0]?.fireplace_fence,
    formData.comparables[0]?.sprinkler,
    formData.comparables[1]?.sqft,
    formData.comparables[1]?.sale_price,
    formData.comparables[1]?.list_price,
    formData.comparables[1]?.price_per_sqft,
    formData.comparables[1]?.bathrooms,
    formData.comparables[1]?.roof,
    formData.comparables[1]?.kitchen_equip,
    formData.comparables[1]?.extra_features,
    formData.comparables[1]?.garage,
    formData.comparables[1]?.pool,
    formData.comparables[1]?.fireplace_fence,
    formData.comparables[1]?.sprinkler,
    formData.comparables[2]?.sqft,
    formData.comparables[2]?.sale_price,
    formData.comparables[2]?.list_price,
    formData.comparables[2]?.price_per_sqft,
    formData.comparables[2]?.bathrooms,
    formData.comparables[2]?.roof,
    formData.comparables[2]?.kitchen_equip,
    formData.comparables[2]?.extra_features,
    formData.comparables[2]?.garage,
    formData.comparables[2]?.pool,
    formData.comparables[2]?.fireplace_fence,
    formData.comparables[2]?.sprinkler,
  ])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setSuccess(false)

    try {
      // Convert form data to ParsedCMA format
      const subjectFeatures: Record<string, string> = {}
      Object.entries(formData.subject).forEach(([key, value]) => {
        if (key !== 'label' && value) {
          subjectFeatures[key] = value.toString()
        }
      })

      const comparables = formData.comparables.map((comp) => {
        const features: Record<string, string> = {}
        Object.entries(comp).forEach(([key, value]) => {
          if (key !== 'label' && value) {
            features[key] = value.toString()
          }
        })
        return {
          label: comp.label,
          role: 'comp' as const,
          features,
        }
      })

      const parsedCMA = {
        subject: {
          label: formData.subject.label,
          role: 'subject' as const,
          features: subjectFeatures,
        },
        comparables,
      }

      // Save to backend
      const response = await fetch('http://localhost:8000/cma/save', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          agent_name: formData.agent_name,
          agent_license: formData.agent_license || undefined,
          client_name: formData.client_name || undefined,
          title: formData.title || undefined,
          parsed_cma: parsedCMA,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to save CMA')
      }

      const data = await response.json()
      setSavedCmaId(data.id)
      setSuccess(true)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Agent Information */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h2 className="text-2xl font-semibold mb-4 text-blue-400">Agent Information</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1">
              Agent Name <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              required
              value={formData.agent_name}
              onChange={(e) => setFormData({ ...formData, agent_name: e.target.value })}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Agent License</label>
            <input
              type="text"
              value={formData.agent_license}
              onChange={(e) => setFormData({ ...formData, agent_license: e.target.value })}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Client Name</label>
            <input
              type="text"
              value={formData.client_name}
              onChange={(e) => setFormData({ ...formData, client_name: e.target.value })}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">CMA Title</label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              placeholder="e.g., 1234 Main St CMA"
              className="w-full px-3 py-2 bg-gray-900 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>
      </div>

      {/* Subject Property */}
      <PropertySection 
        property={formData.subject} 
        index="subject" 
        title="Subject Property"
        onUpdate={updateProperty}
      />

      {/* Comparables */}
      {formData.comparables.map((comp, idx) => (
        <PropertySection
          key={comp.label}
          property={comp}
          index={idx}
          title={`Comparable ${idx + 1} (${comp.label})`}
          onUpdate={updateProperty}
        />
      ))}

      {/* CMA Summary Section */}
      {formData.subject.sqft && (
        <div className="bg-blue-900/30 rounded-lg p-6 border-2 border-blue-600">
          <h2 className="text-2xl font-semibold mb-4 text-blue-300">CMA Summary</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {formData.comparables.map((comp, idx) => {
              const adjustment = parseFloat(comp.adjustment_amount) || 0
              const adjustedPrice = parseFloat(comp.adjusted_price) || 0
              const salePrice = parseFloat(comp.sale_price) || parseFloat(comp.list_price) || 0
              
              return (
                <div key={idx} className="bg-gray-800 rounded-md p-4">
                  <h3 className="font-semibold text-white mb-2">{comp.label}</h3>
                  <div className="text-sm space-y-1">
                    <div className="text-gray-300">
                      Sale Price: <span className="text-white">${salePrice.toLocaleString()}</span>
                    </div>
                    {adjustment !== 0 && (
                      <div className="text-gray-300">
                        Adjustment: <span className={adjustment > 0 ? 'text-green-400' : 'text-red-400'}>
                          {adjustment > 0 ? '+' : ''}${adjustment.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                        </span>
                      </div>
                    )}
                    {adjustedPrice > 0 && (
                      <div className="text-blue-300 font-semibold pt-2 border-t border-gray-700">
                        Adjusted Price: <span className="text-blue-200">${adjustedPrice.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</span>
                      </div>
                    )}
                  </div>
                </div>
              )
            })}
          </div>
          {(() => {
            const adjustedPrices = formData.comparables
              .map(comp => parseFloat(comp.adjusted_price) || 0)
              .filter(price => price > 0)
            const suggestedPrice = adjustedPrices.length > 0
              ? adjustedPrices.reduce((sum, price) => sum + price, 0) / adjustedPrices.length
              : 0
            
            return suggestedPrice > 0 ? (
              <div className="mt-6 p-4 bg-blue-800/50 rounded-md border border-blue-500">
                <div className="text-lg font-semibold text-blue-200">
                  Suggested List Price: <span className="text-2xl text-white">${suggestedPrice.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</span>
                </div>
                <div className="text-sm text-blue-300 mt-2">
                  Average of {adjustedPrices.length} adjusted comparable{adjustedPrices.length !== 1 ? 's' : ''}
                </div>
              </div>
            ) : null
          })()}
        </div>
      )}

      {/* Submit Button */}
      <div className="flex justify-end gap-4">
        <button
          type="submit"
          disabled={loading || !formData.agent_name}
          className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold rounded-md transition-colors"
        >
          {loading ? 'Saving...' : 'Save CMA'}
        </button>
      </div>

      {/* Messages */}
      {error && (
        <div className="bg-red-900/50 border border-red-700 text-red-200 px-4 py-3 rounded-md">
          <strong>Error:</strong> {error}
        </div>
      )}

      {success && (
        <div className="bg-green-900/50 border border-green-700 text-green-200 px-4 py-3 rounded-md">
          <strong>Success!</strong> CMA saved successfully.
          {savedCmaId && (
            <div className="mt-2 space-y-2">
              <p className="text-sm">CMA ID: <span className="font-mono text-xs">{savedCmaId}</span></p>
              <Link
                href="/cma"
                className="inline-block px-4 py-2 bg-green-700 hover:bg-green-600 text-white text-sm font-semibold rounded-md transition-colors"
              >
                View All CMAs →
              </Link>
            </div>
          )}
        </div>
      )}
    </form>
  )
}

